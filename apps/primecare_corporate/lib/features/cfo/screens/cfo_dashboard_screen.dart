import 'package:primecare_ui/primecare_ui.dart' show PrimeText;
import 'package:primecare_ui/primecare_ui.dart' show DashboardLoadingWidget;
import 'package:primecare_ui/primecare_ui.dart' show PrimeStatusIcon, PrimeStatusTone;
import 'package:primecare_ui/primecare_ui.dart' show PrimePageScaffold;
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'cfo_dashboard_screen_controller.dart';

class CfoDashboardScreen extends ConsumerWidget {
  const CfoDashboardScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final state = ref.watch(cfoDashboardScreenControllerProvider);

    return PrimePageScaffold(
      title: const PrimeText('CfoDashboard'),
      body: state.when(
        data: (_) => _buildContent(context),
        loading: () => const DashboardLoadingWidget(),
        error: (_, __) => const Center(child: PrimeText('Dashboard unavailable.')),
      ),
    );
  }

  Widget _buildContent(BuildContext context) {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          const PrimeStatusIcon(Icons.info_outline, tone: PrimeStatusTone.muted, size: 64),
          const SizedBox(height: 16),
          PrimeText(
            'Dashboard workflow is not implemented. Verified KPI data is unavailable.',
            style: Theme.of(context).textTheme.headlineSmall,
          ),
        ],
      ),
    );
  }
}
