# Reference file: `lib/logic/repositories/base_repository.dart`

Write the fenced block below to `lib/logic/repositories/base_repository.dart` in the destination project, exactly as it is: no
reformatting, the same line endings (LF) and one final newline. Before any edit, its SHA-256
must be:

`852253e9ee80d2ef9458b1a12d32fc90a14b4984ae7773e83aee5e36c917f03f`

When to write it and which edits are allowed afterwards: [INDEX.md](../../../INDEX.md).

````dart
import 'dart:async';

import 'package:blueprint_app/utils/failures.dart';
import 'package:blueprint_app/utils/result.dart';

/// Converts exceptions from storage, backend and plugin SDKs into typed [Result]s.
///
/// Repository implementations wrap each fallible call in [guard] or [guardStream] and override
/// [mapException] to translate their SDK's exception types, calling `super.mapException` last.
///
/// Only [Exception]s are mapped. [Error]s (StateError, TypeError, ...) are programming defects
/// and are rethrown so tests and crash reporting see them instead of a generic failure.
abstract class BaseRepository {
  const BaseRepository();

  /// Runs [operation] and returns its value as [Success], or a mapped [Err].
  Future<Result<T>> guard<T>(Future<T> Function() operation) async {
    try {
      return Success(await operation());
    } on Exception catch (error, stackTrace) {
      return Err(mapException(error, stackTrace));
    }
  }

  /// Wraps each event of [source] in [Success] and each exception in [Err].
  ///
  /// The returned stream forwards cancellation to [source]: cancelling the subscription cancels the
  /// underlying SDK listener. An exception does not close the stream; [source] decides whether more
  /// events follow. Errors (not exceptions) are forwarded unchanged as stream errors.
  Stream<Result<T>> guardStream<T>(Stream<T> source) => source.transform(
    StreamTransformer<T, Result<T>>.fromHandlers(
      handleData: (data, sink) => sink.add(Success(data)),
      handleError: (error, stackTrace, sink) {
        if (error is Exception) {
          sink.add(Err(mapException(error, stackTrace)));
        } else {
          sink.addError(error, stackTrace);
        }
      },
    ),
  );

  /// Maps an exception to a user-safe [Failure]. Override per SDK; fall back to `super`.
  Failure mapException(Exception error, StackTrace stackTrace) => switch (error) {
    TimeoutException() => NetworkFailure(cause: error),
    FormatException() => ValidationFailure(cause: error),
    _ => UnknownFailure(cause: error),
  };
}
````
