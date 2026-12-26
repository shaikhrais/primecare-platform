// Generated directly from SQLite Database (.agents/governance/governance.db)
// Screen Code: clinical_director_reports | Screen Name: ClinicalDirectorReportsScreen
// Target Role: Clinical Director (clinical_director) | Application: Primecare Clinic (ci)
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:primecare_ui/primecare_ui.dart';
import 'package:flutter_core/flutter_core.dart';
import '../workspace/unverified_role_read_status.dart';

final clinical_director_reportsDataProvider = FutureProvider.autoDispose<UnverifiedRoleReadState>((ref) {
  final api = ref.watch(apiClientProvider);
  return readUnverifiedRoleWorkspace(api, '/v1/clinical-director-reports');
}, retry: (_, __) => null);

/// ClinicalDirectorReportsScreen - Governed screen implementation for Primecare Clinic (Clinical Director).
/// Business Purpose: Provides a dedicated management interface within the Primecare Clinic module to enable Clinical Director personnel to oversee, audit, and coordinate operations related to clinicaldirectorreportsscreen.
class ClinicalDirectorReportsScreen extends GovernedConsumerWidget {
  const ClinicalDirectorReportsScreen({super.key});

  @override
  Widget buildScreen(BuildContext context, WidgetRef ref) {
    final theme = context.theme;
    final dataState = ref.watch(clinical_director_reportsDataProvider);

    return Scaffold(
      backgroundColor:  theme.colors.background,
      appBar: AppBar(
        backgroundColor: theme.colors.surface,
        elevation: 1,
        title: Row(
          children: [
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
              decoration: BoxDecoration(
                color:  theme.colors.primary.withOpacity(0.1),
                borderRadius: BorderRadius.circular(8),
                border: Border.all(color:  theme.colors.primary.withOpacity(0.3)),
              ),
              child: Text(
                'CI',
                style:  TextStyle(
                  color: theme.colors.primary,
                  fontSize: 10,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Tooltip(
                message: 'ClinicalDirectorReportsScreen',
                child: Text(
                  'ClinicalDirectorReportsScreen',
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(
                    color: theme.colors.onSurface,
                    fontWeight: FontWeight.bold,
                    fontSize: 17,
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            UnverifiedRoleReadStatus(status: dataState),
            const SizedBox(height: 16),
            // 1. SPECIFIC BUSINESS PURPOSE & USER STORY HEADER CARD
            Container(
              width: double.infinity,
              padding: const EdgeInsets.all(20),
              decoration: BoxDecoration(
                color: theme.colors.surface,
                borderRadius: BorderRadius.circular(16),
                border: Border.all(color:  theme.colors.outline),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Wrap(
                    alignment: WrapAlignment.spaceBetween,
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      Text(
                        'Target Role: Clinical Director',
                        style: TextStyle(fontWeight: FontWeight.bold, color: theme.colors.onSurface, fontSize: 14),
                      ),
                      Container(
                        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                        decoration: BoxDecoration(color:  theme.colors.outline.withOpacity(0.1), borderRadius: BorderRadius.circular(6)),
                        child:  Text('NOT VERIFIED', style: TextStyle(color: theme.colors.onSurfaceVariant, fontSize: 10, fontWeight: FontWeight.bold)),
                      ),
                    ],
                  ),
                  const SizedBox(height: 10),
                  Text('Provides a dedicated management interface within the Primecare Clinic module to enable Clinical Director personnel to oversee, audit, and coordinate operations related to clinicaldirectorreportsscreen.', style:  TextStyle(color: theme.colors.onSurfaceVariant, fontSize: 13, height: 1.5)),
                  const SizedBox(height: 8),
                  Text('User Story: As a Clinical Director, I want to access the ClinicalDirectorReportsScreen within the Primecare Clinic application so that I can review real-time status details, execute core operational workflows, and manage my domain responsibilities.', style:  TextStyle(color: theme.colors.onSurfaceVariant, fontSize: 12, fontStyle: FontStyle.italic)),
                ],
              ),
            ),
            const SizedBox(height: 24),

            // 2. SPECIFIC SECTIONS RENDERED FROM DATABASE RECORDS
            
    Container(
      margin: const EdgeInsets.only(bottom: 20),
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: theme.colors.surface,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color:  theme.colors.outline),
        boxShadow: theme.shadowsSurface1,
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Wrap(
            spacing: 8,
            runSpacing: 8,
            alignment: WrapAlignment.spaceBetween,
            children: [
              Wrap(
                spacing: 8,
                children: [
                   Icon(Icons.dashboard_customize_outlined, color: theme.colors.primary, size: 20),
                  const SizedBox(width: 8),
                  Text(
                    'Header Section',
                    style:  TextStyle(fontWeight: FontWeight.bold, fontSize: 15, color: theme.colors.onSurface),
                  ),
                ],
              ),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                decoration: BoxDecoration(
                  color:  theme.colors.primary.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(6),
                ),
                child: Text(
                  'HEADER',
                  style:  TextStyle(color: theme.colors.primary, fontSize: 10, fontWeight: FontWeight.bold),
                ),
              ),
            ],
          ),
          const SizedBox(height: 6),
          Text(
            'Screen header with report title and timeframe.',
            style:  TextStyle(color: theme.colors.onSurfaceVariant, fontSize: 12),
          ),
          const SizedBox(height: 16),
          
          ...["ClinicalDirectorReportsScreen Screen Root", "ClinicalDirectorReportsScreen Page Title"].map((lbl) => Padding(
            padding: const EdgeInsets.only(bottom: 12.0),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Expanded(
                  child: Text(
                    lbl,
                    style:  TextStyle(fontSize: 13, color: theme.colors.onSurface, fontWeight: FontWeight.w500),
                  ),
                ),
                Semantics(
                  label: lbl.toLowerCase().replaceAll(' ', '_'),
                  child: PrimeButton.secondary(
                    key: Key('btn_${lbl.toLowerCase().replaceAll(' ', '_')}'),
                    label: 'Unavailable',
                    onPressed: null,
                  ),
                ),
              ],
            ),
          )),
        ],
      ),
    ),

    Container(
      margin: const EdgeInsets.only(bottom: 20),
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: theme.colors.surface,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color:  theme.colors.outline),
        boxShadow: theme.shadowsSurface1,
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Wrap(
            spacing: 8,
            runSpacing: 8,
            alignment: WrapAlignment.spaceBetween,
            children: [
              Wrap(
                spacing: 8,
                children: [
                   Icon(Icons.dashboard_customize_outlined, color: theme.colors.primary, size: 20),
                  const SizedBox(width: 8),
                  Text(
                    'Filter Bar Section',
                    style:  TextStyle(fontWeight: FontWeight.bold, fontSize: 15, color: theme.colors.onSurface),
                  ),
                ],
              ),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                decoration: BoxDecoration(
                  color:  theme.colors.primary.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(6),
                ),
                child: Text(
                  'FILTERS',
                  style:  TextStyle(color: theme.colors.primary, fontSize: 10, fontWeight: FontWeight.bold),
                ),
              ),
            ],
          ),
          const SizedBox(height: 6),
          Text(
            'Filters to configure parameters for the report.',
            style:  TextStyle(color: theme.colors.onSurfaceVariant, fontSize: 12),
          ),
          const SizedBox(height: 16),
          
          ...["ClinicalDirectorReportsScreen Screen Root", "ClinicalDirectorReportsScreen Page Title", "ClinicalDirectorReportsScreen Primary Content", "Clinicaldirectorreports Btn 2"].map((lbl) => Padding(
            padding: const EdgeInsets.only(bottom: 12.0),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Expanded(
                  child: Text(
                    lbl,
                    style:  TextStyle(fontSize: 13, color: theme.colors.onSurface, fontWeight: FontWeight.w500),
                  ),
                ),
                Semantics(
                  label: lbl.toLowerCase().replaceAll(' ', '_'),
                  child: PrimeButton.secondary(
                    key: Key('btn_${lbl.toLowerCase().replaceAll(' ', '_')}'),
                    label: 'Unavailable',
                    onPressed: null,
                  ),
                ),
              ],
            ),
          )),
        ],
      ),
    ),

    Container(
      margin: const EdgeInsets.only(bottom: 20),
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: theme.colors.surface,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color:  theme.colors.outline),
        boxShadow: theme.shadowsSurface1,
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Wrap(
            spacing: 8,
            runSpacing: 8,
            alignment: WrapAlignment.spaceBetween,
            children: [
              Wrap(
                spacing: 8,
                children: [
                   Icon(Icons.dashboard_customize_outlined, color: theme.colors.primary, size: 20),
                  const SizedBox(width: 8),
                  Text(
                    'Metrics Summary Section',
                    style:  TextStyle(fontWeight: FontWeight.bold, fontSize: 15, color: theme.colors.onSurface),
                  ),
                ],
              ),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                decoration: BoxDecoration(
                  color:  theme.colors.primary.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(6),
                ),
                child: Text(
                  'METRICS',
                  style:  TextStyle(color: theme.colors.primary, fontSize: 10, fontWeight: FontWeight.bold),
                ),
              ),
            ],
          ),
          const SizedBox(height: 6),
          Text(
            'Total counters and summaries for selected parameters.',
            style:  TextStyle(color: theme.colors.onSurfaceVariant, fontSize: 12),
          ),
          const SizedBox(height: 16),
          
          ...["ClinicalDirectorReportsScreen Screen Root", "ClinicalDirectorReportsScreen Page Title", "ClinicalDirectorReportsScreen Primary Content", "Clinicaldirectorreports Btn 2"].map((lbl) => Padding(
            padding: const EdgeInsets.only(bottom: 12.0),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Expanded(
                  child: Text(
                    lbl,
                    style:  TextStyle(fontSize: 13, color: theme.colors.onSurface, fontWeight: FontWeight.w500),
                  ),
                ),
                Semantics(
                  label: lbl.toLowerCase().replaceAll(' ', '_'),
                  child: PrimeButton.secondary(
                    key: Key('btn_${lbl.toLowerCase().replaceAll(' ', '_')}'),
                    label: 'Unavailable',
                    onPressed: null,
                  ),
                ),
              ],
            ),
          )),
        ],
      ),
    ),

    Container(
      margin: const EdgeInsets.only(bottom: 20),
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: theme.colors.surface,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color:  theme.colors.outline),
        boxShadow: theme.shadowsSurface1,
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Wrap(
            spacing: 8,
            runSpacing: 8,
            alignment: WrapAlignment.spaceBetween,
            children: [
              Wrap(
                spacing: 8,
                children: [
                   Icon(Icons.dashboard_customize_outlined, color: theme.colors.primary, size: 20),
                  const SizedBox(width: 8),
                  Text(
                    'Chart Area Section',
                    style:  TextStyle(fontWeight: FontWeight.bold, fontSize: 15, color: theme.colors.onSurface),
                  ),
                ],
              ),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                decoration: BoxDecoration(
                  color:  theme.colors.primary.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(6),
                ),
                child: Text(
                  'CHART',
                  style:  TextStyle(color: theme.colors.primary, fontSize: 10, fontWeight: FontWeight.bold),
                ),
              ),
            ],
          ),
          const SizedBox(height: 6),
          Text(
            'Visual graphs and comparative diagrams.',
            style:  TextStyle(color: theme.colors.onSurfaceVariant, fontSize: 12),
          ),
          const SizedBox(height: 16),
          
          ...["ClinicalDirectorReportsScreen Primary Content", "Clinicaldirectorreports Content", "Clinicaldirectorreports Title", "Clinicaldirectorreports Screen"].map((lbl) => Padding(
            padding: const EdgeInsets.only(bottom: 12.0),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Expanded(
                  child: Text(
                    lbl,
                    style:  TextStyle(fontSize: 13, color: theme.colors.onSurface, fontWeight: FontWeight.w500),
                  ),
                ),
                Semantics(
                  label: lbl.toLowerCase().replaceAll(' ', '_'),
                  child: PrimeButton.secondary(
                    key: Key('btn_${lbl.toLowerCase().replaceAll(' ', '_')}'),
                    label: 'Unavailable',
                    onPressed: null,
                  ),
                ),
              ],
            ),
          )),
        ],
      ),
    ),

    Container(
      margin: const EdgeInsets.only(bottom: 20),
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: theme.colors.surface,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color:  theme.colors.outline),
        boxShadow: theme.shadowsSurface1,
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Wrap(
            spacing: 8,
            runSpacing: 8,
            alignment: WrapAlignment.spaceBetween,
            children: [
              Wrap(
                spacing: 8,
                children: [
                   Icon(Icons.dashboard_customize_outlined, color: theme.colors.primary, size: 20),
                  const SizedBox(width: 8),
                  Text(
                    'Export Actions Section',
                    style:  TextStyle(fontWeight: FontWeight.bold, fontSize: 15, color: theme.colors.onSurface),
                  ),
                ],
              ),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                decoration: BoxDecoration(
                  color:  theme.colors.primary.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(6),
                ),
                child: Text(
                  'ACTION_BAR',
                  style:  TextStyle(color: theme.colors.primary, fontSize: 10, fontWeight: FontWeight.bold),
                ),
              ),
            ],
          ),
          const SizedBox(height: 6),
          Text(
            'PDF/CSV download buttons.',
            style:  TextStyle(color: theme.colors.onSurfaceVariant, fontSize: 12),
          ),
          const SizedBox(height: 16),
          
          ...["Clinicaldirectorreports Btn 2", "Clinicaldirectorreports Btn 1", "Clinicaldirectorreports Btn 3"].map((lbl) => Padding(
            padding: const EdgeInsets.only(bottom: 12.0),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Expanded(
                  child: Text(
                    lbl,
                    style:  TextStyle(fontSize: 13, color: theme.colors.onSurface, fontWeight: FontWeight.w500),
                  ),
                ),
                Semantics(
                  label: lbl.toLowerCase().replaceAll(' ', '_'),
                  child: PrimeButton.secondary(
                    key: Key('btn_${lbl.toLowerCase().replaceAll(' ', '_')}'),
                    label: 'Unavailable',
                    onPressed: null,
                  ),
                ),
              ],
            ),
          )),
        ],
      ),
    ),
            const SizedBox(height: 24),

            // 3. GOVERNANCE AUDIT LOG & ALL MAPPED API ENDPOINTS
            Container(
              width: double.infinity,
              padding: const EdgeInsets.all(18),
              decoration: BoxDecoration(
                color:  theme.colors.inverseSurface,
                borderRadius: BorderRadius.circular(14),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                   Text('GOVERNANCE SPECIFICATIONS & ALL API ENDPOINTS', style: TextStyle(color: theme.colors.inverseOnSurface, fontWeight: FontWeight.bold, fontSize: 13)),
                  const SizedBox(height: 8),
                  ...["\u2022 Mapped API: GET /v1/clinical-director-reports"].map((apiStr) => Padding(
                    padding: const EdgeInsets.only(bottom: 4.0),
                    child: Text(apiStr, style:  TextStyle(color: theme.colors.inverseOnSurface, fontSize: 11, fontFamily: 'monospace')),
                  )),
                  const SizedBox(height: 4),
                   Text('• Cypress Selector: data-cy="screen-clinical-director-reports"', style: TextStyle(color: theme.colors.inverseOnSurface, fontSize: 12, fontFamily: 'monospace')),
                  const SizedBox(height: 4),
                   Text('• Accessibility: NOT VERIFIED', style: TextStyle(color: theme.colors.inverseOnSurface, fontSize: 12)),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
