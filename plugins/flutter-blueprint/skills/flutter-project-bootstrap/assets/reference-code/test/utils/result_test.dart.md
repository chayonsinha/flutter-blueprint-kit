# Reference file: `test/utils/result_test.dart`

Write the fenced block below to `test/utils/result_test.dart` in the destination project, exactly as it is: no
reformatting, the same line endings (LF) and one final newline. Before any edit, its SHA-256
must be:

`4a173cf690c74ee15cc803b3e8a2d9d0c8c8b786ca3141c64c01f401f298b86e`

When to write it and which edits are allowed afterwards: [INDEX.md](../../INDEX.md).

````dart
import 'package:blueprint_app/utils/failures.dart';
import 'package:blueprint_app/utils/result.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  group('Result', () {
    test('Success exposes its value and folds to the success branch', () {
      const Result<int> result = Success(2);

      expect(result.isSuccess, isTrue);
      expect(result.valueOrNull, 2);
      expect(result.failureOrNull, isNull);
      expect(result.fold((value) => 'value $value', (failure) => 'failure'), 'value 2');
    });

    test('Err exposes its failure and folds to the failure branch', () {
      const Result<int> result = Err(NetworkFailure());

      expect(result.isSuccess, isFalse);
      expect(result.valueOrNull, isNull);
      expect(result.failureOrNull, const NetworkFailure());
      expect(result.fold((value) => 'value', (failure) => failure.runtimeType), NetworkFailure);
    });

    test('map transforms success and passes failures through', () {
      expect(const Success(2).map((value) => value * 10), const Success(20));
      expect(const Err<int>(CacheFailure()).map((value) => value * 10), const Err<int>(CacheFailure()));
    });

    test('equality compares the variant and payload', () {
      expect(const Success(1), const Success(1));
      expect(const Success(1), isNot(const Success(2)));
      expect(const Err<int>(AuthFailure()), isNot(const Err<int>(PermissionFailure())));
    });
  });

  group('Failure', () {
    test('equality ignores cause so tests compare kind and user message', () {
      expect(NetworkFailure(cause: Exception('a')), NetworkFailure(cause: Exception('b')));
      expect(const NetworkFailure(), isNot(const NetworkFailure(message: 'Offline')));
    });

    test('kinds stay distinct even with the same message', () {
      expect(const AuthFailure(message: 'x'), isNot(const PermissionFailure(message: 'x')));
    });

    test('ValidationFailure includes the field in equality', () {
      expect(const ValidationFailure(field: 'email'), isNot(const ValidationFailure(field: 'name')));
    });

    test('default messages are user-facing and non-empty', () {
      const failures = <Failure>[
        AuthFailure(),
        NetworkFailure(),
        PermissionFailure(),
        ValidationFailure(),
        ConflictFailure(),
        CacheFailure(),
        UnknownFailure(),
      ];
      for (final failure in failures) {
        expect(failure.message, isNotEmpty);
        expect(failure.message, isNot(contains('Exception')));
      }
    });
  });
}
````
