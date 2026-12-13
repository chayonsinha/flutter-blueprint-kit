# Reference file: `lib/logic/providers/app_provider.dart`

Write the fenced block below to `lib/logic/providers/app_provider.dart` in the destination project, exactly as it is: no
reformatting, the same line endings (LF) and one final newline. Before any edit, its SHA-256
must be:

`55c5adf87a4d76d6d6b72e1d2035b8585a42aa9d3717f0d2cc1dd311b589f826`

When to write it and which edits are allowed afterwards: [INDEX.md](../../../INDEX.md).

````dart
import 'package:flutter/widgets.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

/// Composition root for app-scope dependencies.
///
/// Registration order is the dependency order: repositories and services first, then domain
/// BLoCs, then global Cubits. A `create` callback may `context.read` anything registered before it;
/// logic classes themselves receive dependencies through their constructors only.
///
/// Pass already-initialized startup dependencies (typed config, opened local stores) through the
/// constructor from `main.dart`. Route- or item-specific Cubits do not belong here: provide them in
/// a local BlocProvider next to the page that owns them.
class AppProviderSetup {
  const AppProviderSetup();

  /// Repositories and services. Use `dispose:` for anything that holds resources.
  List<RepositoryProvider<Object>> getRepositoryProviders() => [
    // RepositoryProvider<SettingsRepository>(create: (_) => LocalSettingsRepository(_preferences)),
  ];

  /// Multi-event domain workflows (for example the session/auth BLoC).
  List<BlocProvider<StateStreamableSource<Object?>>> getAppBlocs() => [
    // BlocProvider<SessionBloc>(create: (context) => SessionBloc(context.read<AuthRepository>())),
  ];

  /// App-scope Cubits (preferences, theme). They may depend on the BLoCs above.
  List<BlocProvider<StateStreamableSource<Object?>>> getAppCubits() => [
    // BlocProvider<ThemeCubit>(create: (context) => ThemeCubit(context.read<SettingsRepository>())),
  ];

  /// Wraps [child] with every registered provider, outermost first.
  Widget wrap(Widget child) {
    final blocs = [...getAppBlocs(), ...getAppCubits()];
    Widget tree = child;
    // MultiBlocProvider/MultiRepositoryProvider assert a non-empty list, so skip empty groups.
    if (blocs.isNotEmpty) tree = MultiBlocProvider(providers: blocs, child: tree);
    final repositories = getRepositoryProviders();
    if (repositories.isNotEmpty) tree = MultiRepositoryProvider(providers: repositories, child: tree);
    return tree;
  }
}
````
