# Reference file: `test/logic/app_provider_test.dart`

Write the fenced block below to `test/logic/app_provider_test.dart` in the destination project, exactly as it is: no
reformatting, the same line endings (LF) and one final newline. Before any edit, its SHA-256
must be:

`2dd5a858c41df60491dcd4f143b9b3d7e3c6d04e17338cf2739c3b1ad774bd7b`

When to write it and which edits are allowed afterwards: [INDEX.md](../../INDEX.md).

````dart
import 'package:blueprint_app/logic/providers/app_provider.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:flutter_test/flutter_test.dart';

class _CounterRepository {
  int initial() => 7;
}

class _CounterCubit extends Cubit<int> {
  _CounterCubit(_CounterRepository repository) : super(repository.initial());
}

class _RegisteredSetup extends AppProviderSetup {
  const _RegisteredSetup();

  @override
  List<RepositoryProvider<Object>> getRepositoryProviders() => [
    RepositoryProvider<_CounterRepository>(create: (_) => _CounterRepository()),
  ];

  @override
  List<BlocProvider<StateStreamableSource<Object?>>> getAppCubits() => [
    BlocProvider<_CounterCubit>(create: (context) => _CounterCubit(context.read<_CounterRepository>())),
  ];
}

void main() {
  testWidgets('an unpopulated setup renders its child', (tester) async {
    await tester.pumpWidget(const AppProviderSetup().wrap(const Text('ready', textDirection: TextDirection.ltr)));

    expect(find.text('ready'), findsOneWidget);
  });

  testWidgets('cubits can read repositories registered before them', (tester) async {
    await tester.pumpWidget(
      const _RegisteredSetup().wrap(
        Builder(
          builder: (context) => Text('${context.watch<_CounterCubit>().state}', textDirection: TextDirection.ltr),
        ),
      ),
    );

    expect(find.text('7'), findsOneWidget);
  });
}
````
