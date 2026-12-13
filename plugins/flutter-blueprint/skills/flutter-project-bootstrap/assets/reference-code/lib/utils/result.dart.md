# Reference file: `lib/utils/result.dart`

Write the fenced block below to `lib/utils/result.dart` in the destination project, exactly as it is: no
reformatting, the same line endings (LF) and one final newline. Before any edit, its SHA-256
must be:

`b74e2fe3a2af65da1eae16eee4925720e208fcdd651d04786753076e57a47d9b`

When to write it and which edits are allowed afterwards: [INDEX.md](../../INDEX.md).

````dart
import 'package:blueprint_app/utils/failures.dart';

/// Outcome of a fallible repository operation: either a [Success] value or a typed [Failure].
///
/// Use `switch` for exhaustive handling, or [fold] when both branches produce a value.
sealed class Result<T> {
  const Result();

  bool get isSuccess => this is Success<T>;

  /// The value on success, otherwise null. Prefer `switch`/[fold] when `T` itself is nullable.
  T? get valueOrNull => switch (this) {
    Success<T>(:final value) => value,
    Err<T>() => null,
  };

  /// The failure on error, otherwise null.
  Failure? get failureOrNull => switch (this) {
    Success<T>() => null,
    Err<T>(:final failure) => failure,
  };

  R fold<R>(R Function(T value) onSuccess, R Function(Failure failure) onFailure) => switch (this) {
    Success<T>(:final value) => onSuccess(value),
    Err<T>(:final failure) => onFailure(failure),
  };

  /// Transforms the success value; failures pass through unchanged.
  Result<R> map<R>(R Function(T value) transform) => switch (this) {
    Success<T>(:final value) => Success(transform(value)),
    Err<T>(:final failure) => Err(failure),
  };
}

final class Success<T> extends Result<T> {
  const Success(this.value);

  final T value;

  @override
  bool operator ==(Object other) => other is Success<T> && other.value == value;

  @override
  int get hashCode => Object.hash(Success, value);

  @override
  String toString() => 'Success($value)';
}

final class Err<T> extends Result<T> {
  const Err(this.failure);

  final Failure failure;

  @override
  bool operator ==(Object other) => other is Err<T> && other.failure == failure;

  @override
  int get hashCode => Object.hash(Err, failure);

  @override
  String toString() => 'Err($failure)';
}
````
