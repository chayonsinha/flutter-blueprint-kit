# Reference file: `test/logic/base_repository_test.dart`

Write the fenced block below to `test/logic/base_repository_test.dart` in the destination project, exactly as it is: no
reformatting, the same line endings (LF) and one final newline. Before any edit, its SHA-256
must be:

`65b0ce71065bbe7b9f3390341fdecf529e9ed4228efde6f46e7d505037f47f60`

When to write it and which edits are allowed afterwards: [INDEX.md](../../INDEX.md).

````dart
import 'dart:async';

import 'package:blueprint_app/logic/repositories/base_repository.dart';
import 'package:blueprint_app/utils/failures.dart';
import 'package:blueprint_app/utils/result.dart';
import 'package:flutter_test/flutter_test.dart';

class _ConflictException implements Exception {}

class _TestRepository extends BaseRepository {
  const _TestRepository();

  @override
  Failure mapException(Exception error, StackTrace stackTrace) => switch (error) {
    _ConflictException() => ConflictFailure(cause: error),
    _ => super.mapException(error, stackTrace),
  };
}

void main() {
  const repository = _TestRepository();

  group('guard', () {
    test('returns Success with the operation value', () async {
      expect(await repository.guard(() async => 42), const Success(42));
    });

    test('maps the default exception kinds', () async {
      expect((await repository.guard<int>(() => throw TimeoutException('slow'))).failureOrNull, isA<NetworkFailure>());
      expect(
        (await repository.guard<int>(() => throw const FormatException('bad'))).failureOrNull,
        isA<ValidationFailure>(),
      );
      expect((await repository.guard<int>(() => throw Exception('x'))).failureOrNull, isA<UnknownFailure>());
    });

    test('uses subclass mappings before the defaults and keeps the cause', () async {
      final exception = _ConflictException();
      final failure = (await repository.guard<int>(() => throw exception)).failureOrNull;

      expect(failure, isA<ConflictFailure>());
      expect(failure?.cause, same(exception));
    });

    test('does not leak raw exception text into the user message', () async {
      final failure = (await repository.guard<int>(() => throw Exception('secret token 123'))).failureOrNull;

      expect(failure?.message, isNot(contains('secret')));
    });

    test('rethrows Errors because they are programming defects', () async {
      await expectLater(repository.guard<int>(() => throw StateError('bug')), throwsStateError);
    });
  });

  group('guardStream', () {
    test('wraps data, maps exceptions and keeps listening', () async {
      final source = StreamController<int>();
      final results = <Result<int>>[];
      final subscription = repository.guardStream(source.stream).listen(results.add);

      source
        ..add(1)
        ..addError(TimeoutException('slow'))
        ..add(2);
      await pumpEventQueue();

      expect(results, [const Success(1), const Err<int>(NetworkFailure()), const Success(2)]);
      await subscription.cancel();
      await source.close();
    });

    test('cancelling the result cancels the source subscription', () async {
      var cancelled = false;
      final source = StreamController<int>(onCancel: () => cancelled = true);

      final subscription = repository.guardStream(source.stream).listen((_) {});
      await subscription.cancel();

      expect(cancelled, isTrue);
      await source.close();
    });

    test('forwards Errors as stream errors instead of mapping them', () async {
      final source = StreamController<int>();
      final errors = <Object>[];
      final subscription = repository.guardStream(source.stream).listen((_) {}, onError: errors.add);

      source.addError(StateError('bug'));
      await pumpEventQueue();

      expect(errors.single, isStateError);
      await subscription.cancel();
      await source.close();
    });
  });
}
````
