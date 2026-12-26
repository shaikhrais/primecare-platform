import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_core/flutter_core.dart';
import 'package:primecare_ui/primecare_ui.dart' show PrimeButton, PrimeStatusBadge, PrimeStatusTone, PrimeText;
import 'package:primecare_ui/src/features/generated_screens/psw_shift_tracker.dart';
import 'package:primecare_ui/src/features/generated_screens/psw_tasks.dart';
import 'package:primecare_ui/src/features/generated_screens/clinical_director_reports.dart';
import 'package:primecare_ui/src/theme/prime_theme.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'auth_design_test.dart' show localized;

class UnverifiedRoleApiFixture extends Fake implements ApiClient {
  final calls = <String>[];
  final result = Completer<ApiResponse>();

  @override
  Future<ApiResponse> get(String path, {Map<String, dynamic>? queryParameters}) {
    calls.add(path);
    return result.future;
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    await EasyLocalization.ensureInitialized();
  });

  const fixtures = <(Widget, String)>[
    (PswShiftTrackerScreen(), '/v1/psw-shift-tracker'),
    (PswTasksScreen(), '/v1/psw-tasks'),
    (ClinicalDirectorReportsScreen(), '/v1/clinical-director-reports'),
  ];
  final outcomes = <(String, ApiResponse?, String)>[
    ('transport exception', null,
      'Data unavailable. This workflow is not verified.'),
    ('denied', ApiResponse(statusCode: 403, data: {'private': 'private fixture payload'}),
      'Data unavailable. This workflow is not verified.'),
    ('invalid shape', ApiResponse(statusCode: 200, data: ['private fixture payload']),
      'Data unavailable. This workflow is not verified.'),
    ('empty', ApiResponse(statusCode: 200, data: <String, dynamic>{}),
      'No data returned. This workflow is not verified.'),
    ('unvalidated response', ApiResponse(statusCode: 200, data: {'private': 'private fixture payload'}),
      'Response received. Operational data and actions are not verified.'),
  ];

  for (final (screen, endpoint) in fixtures) {
    for (final width in [320.0, 390.0, 1440.0]) {
      for (final (name, response, expected) in outcomes) {
        testWidgets('$endpoint at ${width.toInt()}px $name does not present fake readiness or enabled actions', (tester) async {
          tester.view.physicalSize = Size(width, 844);
          tester.view.devicePixelRatio = 1;
          addTearDown(tester.view.resetPhysicalSize);
          addTearDown(tester.view.resetDevicePixelRatio);
          final api = UnverifiedRoleApiFixture();
          await tester.pumpWidget(ProviderScope(
            overrides: [apiClientProvider.overrideWithValue(api)],
            child: PrimeTheme(
              data: const PrimeThemeData(), bootstrap: false,
              child: localized(AppShellBoundary(child: screen)),
            ),
          ));
          await tester.pump();
          expect(find.text('Checking data availability…'), findsOneWidget);
          expect(api.calls, [endpoint]);
          expect(tester.takeException(), isNull, reason: 'Loading layout must not overflow');

          if (response == null) {
            api.result.completeError(StateError('private fixture payload'));
          } else {
            api.result.complete(response);
          }
          await tester.pumpAndSettle();
          expect(find.text(expected), findsOneWidget);
          expect(find.text('NOT VERIFIED'), findsOneWidget);
          final badge = tester.widget<PrimeStatusBadge>(find.widgetWithText(PrimeStatusBadge, 'NOT VERIFIED'));
          expect(badge.tone, PrimeStatusTone.muted);
          expect(badge.label, 'NOT VERIFIED');
          expect(find.widgetWithText(PrimeText, '• Accessibility: NOT VERIFIED'), findsOneWidget);
          expect(find.text('100% READY'), findsNothing);
          expect(find.textContaining('WCAG 2.2 AA: PASSED'), findsNothing);
          expect(find.textContaining('private fixture payload'), findsNothing);
          expect(find.text('Execute Action'), findsNothing);
          final controls = tester.widgetList<PrimeButton>(
            find.byType(PrimeButton, skipOffstage: false)).toList();
          expect(controls, isNotEmpty);
          expect(controls.every((button) =>
            button.label == 'Unavailable' && button.onPressed == null), isTrue);
          await tester.pump(const Duration(seconds: 2));
          expect(api.calls, [endpoint], reason: 'No automatic retry on failed or denied reads');
          expect(tester.takeException(), isNull);
        });
      }
    }
  }
}
