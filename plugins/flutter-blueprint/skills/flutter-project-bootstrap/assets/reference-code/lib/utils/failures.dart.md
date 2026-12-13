# Reference file: `lib/utils/failures.dart`

Write the fenced block below to `lib/utils/failures.dart` in the destination project, exactly as it is: no
reformatting, the same line endings (LF) and one final newline. Before any edit, its SHA-256
must be:

`7f73fb20280b5be961bd12e53991afce9ce6652c264c77f804d35b2c56b39cc9`

When to write it and which edits are allowed afterwards: [INDEX.md](../../INDEX.md).

````dart
import 'package:equatable/equatable.dart';

/// Typed repository failure. [message] is safe to show to users: never put raw SDK text, paths,
/// identifiers or personal data in it. [cause] keeps the original error for logging only and is
/// excluded from equality so tests compare the failure kind and message.
sealed class Failure extends Equatable {
  const Failure(this.message, {this.cause});

  final String message;
  final Object? cause;

  @override
  List<Object?> get props => [message];

  @override
  String toString() => '$runtimeType($message)';
}

/// The user must sign in again, or the session is missing/expired.
final class AuthFailure extends Failure {
  const AuthFailure({String message = 'Please sign in again.', super.cause}) : super(message);
}

/// No connectivity, a timeout, or an unreachable service. Usually retryable.
final class NetworkFailure extends Failure {
  const NetworkFailure({String message = 'Check your connection and try again.', super.cause}) : super(message);
}

/// The signed-in identity is not allowed to perform the operation.
final class PermissionFailure extends Failure {
  const PermissionFailure({String message = 'You do not have access to this.', super.cause}) : super(message);
}

/// Input or stored data failed validation. [field] names the offending input when known.
final class ValidationFailure extends Failure {
  const ValidationFailure({String message = 'Some information is not valid.', this.field, super.cause})
    : super(message);

  final String? field;

  @override
  List<Object?> get props => [message, field];
}

/// A concurrent change, revision mismatch or duplicate. Callers decide whether to reload or merge.
final class ConflictFailure extends Failure {
  const ConflictFailure({String message = 'This was changed elsewhere. Reload and try again.', super.cause})
    : super(message);
}

/// Local storage could not be read or written.
final class CacheFailure extends Failure {
  const CacheFailure({String message = 'Saved data could not be accessed.', super.cause}) : super(message);
}

/// Anything not mapped above. Log [cause]; show only [message].
final class UnknownFailure extends Failure {
  const UnknownFailure({String message = 'Something went wrong. Please try again.', super.cause}) : super(message);
}
````
