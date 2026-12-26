import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_core/flutter_core.dart' show ApiClient, ApiResponse;
import '../../components/prime_text.dart';

/// This scaffold has no verified operational contract. Retain only the
/// transport outcome, never the response payload or a simulated success.
enum UnverifiedRoleReadState { empty, unvalidatedResponse }

Future<UnverifiedRoleReadState> readUnverifiedRoleWorkspace(
  ApiClient api,
  String endpoint,
) async {
  final ApiResponse response;
  try {
    response = await api.get(endpoint);
  } catch (_) {
    throw StateError('Workspace data unavailable');
  }
  if (!response.isSuccess || response.error != null) {
    throw StateError('Workspace data unavailable');
  }
  final payload = response.data;
  if (payload is! Map || payload.keys.any((key) => key is! String)) {
    throw const FormatException('Invalid workspace response');
  }
  return payload.isEmpty
      ? UnverifiedRoleReadState.empty
      : UnverifiedRoleReadState.unvalidatedResponse;
}

/// A receipt is not proof of implementation, permission, or clinical data.
class UnverifiedRoleReadStatus extends StatelessWidget {
  const UnverifiedRoleReadStatus({super.key, required this.status});
  final AsyncValue<UnverifiedRoleReadState> status;

  @override
  Widget build(BuildContext context) => Semantics(
    liveRegion: true,
    child: PrimeText(
      status.when(
        skipLoadingOnRefresh: false,
        skipLoadingOnReload: false,
        skipError: false,
        loading: () => 'Checking data availability…',
        error: (_, __) => 'Data unavailable. This workflow is not verified.',
        data: (result) => switch (result) {
          UnverifiedRoleReadState.empty =>
            'No data returned. This workflow is not verified.',
          UnverifiedRoleReadState.unvalidatedResponse =>
            'Response received. Operational data and actions are not verified.',
        },
      ),
      key: const ValueKey('unverified-role-read-status'),
    ),
  );
}
