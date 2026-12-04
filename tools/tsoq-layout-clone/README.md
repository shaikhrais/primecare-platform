# Printing layout clone

Static Cloudflare Pages site. Top navigation, product sidebar and footer stay in place while content is fetched. Default loading delay: 3 seconds.

Open Loading settings at the bottom right to change the delay (0 to 15 seconds). The preference is saved in this browser. Change dist/config.js to set the default for all new visitors.

Deploy dist/ with Cloudflare Pages direct upload, or:

    npx wrangler pages deploy dist --project-name tsoq-layout-clone

No build command is needed. All page paths can be opened directly. Browser Back and Forward load content through the same loader. Search Products filters the sidebar.

This is an independent layout preview. The copied source's analytics scripts have been removed. Orders, payments and contact submissions are disabled. Original catalog and downloadable artwork template links can open the original website.
