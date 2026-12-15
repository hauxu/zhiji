import 'package:flutter_test/flutter_test.dart';
import 'package:goalday/sync/api.dart';
import 'package:goalday/sync/updater.dart';

void main() {
  group('更新包文件名白名单', () {
    test('正常资产名原样返回', () {
      expect(Updater.safeNameOf('zhiji-5.16.33.apk'), 'zhiji-5.16.33.apk');
      expect(
        Updater.safeNameOf('zhiji-v5.16.33-windows-portable.zip'),
        'zhiji-v5.16.33-windows-portable.zip',
      );
    });

    test('带目录的路径只取最后一段，越界前缀被丢弃', () {
      expect(
        Updater.safeNameOf('updates/zhiji-5.16.33.apk'),
        'zhiji-5.16.33.apk',
      );
      expect(Updater.safeNameOf('../zhiji-5.16.33.apk'), 'zhiji-5.16.33.apk');
    });

    test('拒绝 .. 片段', () {
      for (final bad in ['..zip', 'a..b.apk', '....zip']) {
        expect(
          () => Updater.safeNameOf(bad),
          throwsA(isA<SyncException>()),
          reason: bad,
        );
      }
    });

    test('拒绝非更新包扩展名', () {
      for (final bad in ['zhiji.exe', 'zhiji.apk.txt', 'zhiji']) {
        expect(
          () => Updater.safeNameOf(bad),
          throwsA(isA<SyncException>()),
          reason: bad,
        );
      }
    });

    test('拒绝空格与中文等白名单外字符', () {
      for (final bad in ['zhiji 5.apk', '之计.apk', 'zhiji#.apk']) {
        expect(
          () => Updater.safeNameOf(bad),
          throwsA(isA<SyncException>()),
          reason: bad,
        );
      }
    });
  });
}
