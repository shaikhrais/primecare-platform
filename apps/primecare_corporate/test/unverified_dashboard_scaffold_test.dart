import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:primecare_ui/src/theme/prime_theme.dart';
import 'package:primecare_corporate/features/ceo/screens/ceo_dashboard_screen.dart';
import 'package:primecare_corporate/features/ceo/screens/ceo_dashboard_screen_controller.dart';
import 'package:primecare_corporate/features/cfo/screens/cfo_dashboard_screen.dart';
import 'package:primecare_corporate/features/cfo/screens/cfo_dashboard_screen_controller.dart';
import 'package:primecare_corporate/features/cto/screens/cto_dashboard_screen.dart';
import 'package:primecare_corporate/features/cto/screens/cto_dashboard_screen_controller.dart';

void main() {
  final fixtures = <(Widget, Future<void> Function(ProviderContainer))>[
    (const CeoDashboardScreen(), (container) =>
      container.read(ceoDashboardScreenControllerProvider.notifier).performAction()),
    (const CfoDashboardScreen(), (container) =>
      container.read(cfoDashboardScreenControllerProvider.notifier).performAction()),
    (const CtoDashboardScreen(), (container) =>
      container.read(ctoDashboardScreenControllerProvider.notifier).performAction()),
  ];
  for (final (screen, unsupported) in fixtures) {
    testWidgets('${screen.runtimeType} renders actual scaffold state honestly', (tester) async {
      final container = ProviderContainer();
      addTearDown(container.dispose);
      await tester.pumpWidget(UncontrolledProviderScope(
        container: container,
        child: PrimeTheme(data: const PrimeThemeData(), bootstrap: false,
          child: MaterialApp(home: screen)),
      ));
      await tester.pumpAndSettle();
      expect(find.text('Dashboard workflow is not implemented. Verified KPI data is unavailable.'), findsOneWidget);
      expect(find.textContaining('fully implemented'), findsNothing);
      expect(find.byIcon(Icons.check_circle_outline), findsNothing);
      // The real scaffold controller refuses the action; no external operation.
      await unsupported(container);
      await tester.pumpAndSettle();
      expect(find.text('Dashboard unavailable.'), findsOneWidget);
      expect(find.textContaining('UnsupportedError'), findsNothing);
      expect(find.textContaining('This workflow is not implemented'), findsNothing);
      expect(tester.takeException(), isNull);
    });
  }
}
