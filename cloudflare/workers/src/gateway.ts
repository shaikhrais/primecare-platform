import {BaseWorker, workerHandler} from './core/base-worker';
import type {EndpointAnalyticsDataset} from './endpoint-analytics';
import {recordEndpointTraffic} from './endpoint-traffic';
import {observeEndpointResponseBody} from './endpoint-body-traffic';
import governedReadAliases from './governed-read-aliases.json';
import externalCalls from '../../../tools/governance-production/external-call-registration.json';
import callPreparation from '../../../tools/governance-production/internal-call-preparation-registration.json';
import callEvents from '../../../tools/governance-production/internal-call-events-registration.json';
import callContracts from '../../../tools/governance-production/internal-call-contracts-registration.json';
import contactContracts from '../../../tools/governance-production/voice-contact-contracts-registration.json';
import voiceContracts from '../../../tools/governance-production/twilio-contracts-registration.json';
import communicationContracts from '../../../packages/shared/src/communications/registered-contracts.json';
interface Service { fetch(request: Request): Promise<Response> }
interface Env {
  VAPI_CALLBACK?: Service; EXTERNAL_CALLS?: Service; INTERNAL_CALLS?: Service; VOICE_CONTACT?: Service; AUTH: Service; CLIENT: Service; PROVIDER: Service; VISIT: Service;
  NOTES: Service; BILLING: Service; SCHEDULING: Service; NOTIFICATION: Service;
  VERIFICATION: Service; COMPLIANCE: Service; GOVERNANCE: Service; FRANCHISE_REPORTING: Service;
}

type GatewayEnv=Env & {ENDPOINT_TRAFFIC_ENABLED?:string; ENDPOINT_ANALYTICS?:EndpointAnalyticsDataset;ENDPOINT_BODY_ANALYTICS?:EndpointAnalyticsDataset};

const routes: Record<string, keyof Env> = {
  auth: 'AUTH', client: 'CLIENT', provider: 'PROVIDER', providers: 'PROVIDER',
  visit: 'VISIT', visits: 'VISIT', notes: 'NOTES', billing: 'BILLING', scheduling: 'SCHEDULING',
  notification: 'NOTIFICATION', notifications: 'NOTIFICATION', verification: 'VERIFICATION',
  compliance: 'COMPLIANCE', governance: 'GOVERNANCE', 'franchise-reporting': 'FRANCHISE_REPORTING',
};

function corsHeaders(request: Request): Headers {
  const origin = request.headers.get('Origin');
  const allowed = origin && /^https:\/\/(?:[a-z0-9-]+\.)?primecare-[a-z0-9-]+\.pages\.dev$/.test(origin);
  const headers = new Headers({
    'Access-Control-Allow-Methods': 'GET,POST,PUT,PATCH,DELETE,OPTIONS',
    'Access-Control-Allow-Headers': 'Authorization,Cache-Control,Content-Type,Idempotency-Key,X-Device-Id,X-Tenant-Id,X-Requested-With,X-Device-Fingerprint,X-Request-Id,X-Correlation-Id,X-Request-Signature,X-App-Version',
    'Access-Control-Max-Age': '86400',
    'Access-Control-Expose-Headers': 'Idempotency-Replayed,X-PrimeCare-External-Request',
    Vary: 'Origin',
  });
  if (allowed) {
    headers.set('Access-Control-Allow-Origin', origin);
    headers.set('Access-Control-Allow-Credentials', 'true');
  }
  return headers;
}

function withGatewayHeaders(request: Request, response: Response): Response {
  if(response.status===101)return response;
  const headers = new Headers(response.headers);
  corsHeaders(request).forEach((value, key) => headers.set(key, value));
  headers.set('x-primecare-gateway', 'cloudflare-worker-typescript');
  headers.set('cache-control', 'no-store');
  return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
}


// The three retired namespace roots are not endpoints. Resolve them without
// consulting telemetry configuration or bindings, including when enabled.
function endpointTrafficEnabled(request:Request,env:GatewayEnv):boolean {
  if (/^\/v1\/(?:public|debug|marketing)\/?$/.test(new URL(request.url).pathname))return false;
  return env.ENDPOINT_TRAFFIC_ENABLED==='1';
}

function observeGatewayResponse(request:Request,response:Response,env:GatewayEnv):Response {
  return endpointTrafficEnabled(request,env)?observeEndpointResponseBody(request,response,env.ENDPOINT_BODY_ANALYTICS):response;
}

export class GatewayWorker extends BaseWorker<GatewayEnv> {
  protected override preflight(request: Request, env:GatewayEnv): Response | null {
    if (request.method === 'OPTIONS') {
      const origin = request.headers.get('Origin');
      const headers = corsHeaders(request);
      return observeGatewayResponse(request,new Response(null, { status: origin && headers.has('Access-Control-Allow-Origin') ? 204 : 403, headers }),env);
    }
    return null;
  }

  protected override async handle(request:Request,env:GatewayEnv):Promise<Response> {
    return observeGatewayResponse(request,await this.dispatch(request,env),env);
  }

  private async dispatch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);
    // Exact canonical read; no prefix routing or duplicate-dashboard alias.
    if(url.pathname==='/v1/clinical/dashboard') {
      if(request.method!=='GET')return withGatewayHeaders(request,Response.json({error:'method_not_allowed'},{status:405,headers:{allow:'GET'}}));
      try {
        return withGatewayHeaders(request,await env.GOVERNANCE.fetch(request));
      } catch {
        // Do not expose binding errors or internal service names to API callers.
        return withGatewayHeaders(request,Response.json({error:'unavailable'},{status:503}));
      }
    }
    const approval=voiceContracts.operations.find(op=>['task.preview','task.approve'].includes(op.key)&&op.path===url.pathname);
    if(approval){
      if(request.method!==approval.method)return withGatewayHeaders(request,Response.json({error:'Method not allowed'},{status:405,headers:{allow:approval.method}}));
      if(!env.VAPI_CALLBACK)return withGatewayHeaders(request,Response.json({error:'approval_unavailable'},{status:503}));
      return withGatewayHeaders(request,await env.VAPI_CALLBACK.fetch(request));
    }
    const call=[...callContracts.operations,...callEvents.operations,...callPreparation.operations].find(op=>op.path===url.pathname);
    if(call){
      if(request.method!==call.method)return withGatewayHeaders(request,Response.json({error:'Method not allowed'},{status:405,headers:{allow:call.method}}));
      if(!env.INTERNAL_CALLS)return withGatewayHeaders(request,Response.json({error:'calls_unavailable'},{status:503}));
      return withGatewayHeaders(request,await env.INTERNAL_CALLS.fetch(request));
    }
    const external=externalCalls.operations.find(op=>op.path===url.pathname);
    if(external){if(request.method!==external.method)return withGatewayHeaders(request,new Response(null,{status:405}));if(!env.EXTERNAL_CALLS)return withGatewayHeaders(request,Response.json({error:'unavailable'},{status:503}));return withGatewayHeaders(request,await env.EXTERNAL_CALLS.fetch(request));}
    const contact=contactContracts.operations.find(op=>op.path===url.pathname);
    if(contact){
      if(request.method!==contact.method)return withGatewayHeaders(request,Response.json({error:'Method not allowed'},{status:405,headers:{allow:contact.method}}));
      if(!env.VOICE_CONTACT)return withGatewayHeaders(request,Response.json({error:'voice_unavailable'},{status:503}));
      return withGatewayHeaders(request,await env.VOICE_CONTACT.fetch(request));
    }
    // Registered communication routes retain their canonical path. The native
    // service still enforces current session, API/screen and resource policies.
    const communication=communicationContracts.apis.filter(api=>api.path===url.pathname);
    if(communication.length){
      if(!communication.some(api=>api.method===request.method))return withGatewayHeaders(request,Response.json({error:'Method not allowed'},{status:405,headers:{allow:[...new Set(communication.map(api=>api.method))].join(',')}}));
      return withGatewayHeaders(request,await env.GOVERNANCE.fetch(request));
    }
    // Exact submission compatibility route; share canonical ownership and retry semantics.
    if(url.pathname==='/v1/client/bookings/request'||['/v1/client/bookings/requests','/v1/client/bookings'].includes(url.pathname)&&request.method==='POST') {
      if(request.method!=='POST')return withGatewayHeaders(request,new Response(JSON.stringify({error:'Method not allowed'}),{status:405,headers:{'content-type':'application/json','allow':'POST'}}));
      url.hostname='service';url.pathname='/booking-requests';
      return withGatewayHeaders(request,await env.CLIENT.fetch(new Request(url,request)));
    }
    const alias=governedReadAliases.find(item=>item.path===url.pathname);
    if(alias) {
      // Exact read aliases only: never forward writes to the canonical lifecycle handler.
      if(request.method!=='GET')return withGatewayHeaders(request,new Response(JSON.stringify({error:'Method not allowed'}),{status:405,headers:{'content-type':'application/json','allow':'GET'}}));
      url.hostname='service';url.pathname=alias.targetPath;
      return withGatewayHeaders(request,await env[routes[alias.service]].fetch(new Request(url,request)));
    }
    if(url.pathname==='/v1/user/preferences'){
      if(request.method!=='POST')return withGatewayHeaders(request,Response.json({error:'method_not_allowed'},{status:405,headers:{allow:'POST'}}));
      url.hostname='service';url.pathname='/user/preferences';
      return withGatewayHeaders(request,await env.AUTH.fetch(new Request(url,request)));
    }
    if(url.pathname==='/v1/user/sessions'){
      url.hostname='service';url.pathname='/user/sessions';
      return withGatewayHeaders(request,await env.AUTH.fetch(new Request(url,request)));
    }
    if(url.pathname==='/v1/user/change-password' && request.method==='POST') {
      url.hostname='service';url.pathname='/change-password';
      return withGatewayHeaders(request,await env.AUTH.fetch(new Request(url,request)));
    }
    if(/^\/v1\/admin\/users(?:\/(?:audit|creation-audit)|\/[^/]+(?:\/sessions)?)?$/.test(url.pathname)) {
      url.hostname='service';url.pathname=url.pathname.slice(3);
      return withGatewayHeaders(request,await env.AUTH.fetch(new Request(url,request)));
    }
    if (url.pathname === '/health') {
      const unique = Object.entries(routes).filter(([name]) => !['providers', 'visits', 'notifications'].includes(name));
      const checks = await Promise.all(unique.map(async ([name, binding]) => {
        try { const response = await env[binding].fetch(new Request('https://service/health')); return [name, response.ok]; }
        catch { return [name, false]; }
      }));
      const services = Object.fromEntries(checks);
      const healthy = Object.values(services).every(Boolean);
      return withGatewayHeaders(request, Response.json(
        { status: healthy ? 'healthy' : 'degraded', runtime: 'cloudflare-worker-typescript', services },
        { status: healthy ? 200 : 503 },
      ));
    }
    const match = url.pathname.match(/^\/(?:v1|api)\/([^/]+)(\/.*)?$/);
    if (!match || !routes[match[1]]) return withGatewayHeaders(request, Response.json({ error: 'Route not found' }, { status: 404 }));
    if(match[2]==='/v1/clinical/dashboard')return withGatewayHeaders(request,Response.json({error:'Route not found'},{status:404}));
    url.hostname = 'service';
    url.pathname = match[2] || '/';
    const response = await env[routes[match[1]]].fetch(new Request(url, request));
    return withGatewayHeaders(request, response);
  }
}

const gatewayHandler=workerHandler(new GatewayWorker());
export default {
  ...gatewayHandler,
  async fetch(request:Request,env:GatewayEnv):Promise<Response> {
    if(!endpointTrafficEnabled(request,env))return gatewayHandler.fetch(request,env);
    const start=performance.now();
    let response:Response|undefined;
    try {
      response=await gatewayHandler.fetch(request,env);
      return response;
    } finally {
      try {recordEndpointTraffic(request,response,performance.now()-start,env.ENDPOINT_ANALYTICS);}
      catch { /* Telemetry must not interfere with the API response. */ }
    }
  },
} satisfies ExportedHandler<GatewayEnv>;
