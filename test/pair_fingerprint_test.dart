import 'package:flutter_test/flutter_test.dart';

import 'package:goalday/sync/sync_service.dart';

/// 配对指纹的算法：双方公钥排序后哈希，两台设备必须算出同一个值，
/// 顺序（谁先生成绑定码）不能影响结果。
///
/// 这里直接调用真实实现 [SyncService.fingerprintOf]，不另抄一份算法，
/// 否则实现改了（前缀、截断长度、大小写）测试还会照样绿。
void main() {
  const pubA = 'BpxZ1uJc0e+eWq1k3rGmSJb0m0A9j0VQ0nFk5m8wO2E=';
  const pubB = 'ObU7MCichpJ6iVC6BdNC+kL4cQ2wZ0mS8k1nJ3pQ5rA=';

  test('固定公钥对的指纹锁定为已知值', () {
    // 算法一旦变动，这里会直接暴露，属于有意的「金丝雀」断言。
    expect(SyncService.fingerprintOf(pubA, pubB), 'AC32-4352');
  });

  test('两台设备算出的指纹一致', () {
    expect(
      SyncService.fingerprintOf(pubA, pubB),
      SyncService.fingerprintOf(pubB, pubA),
    );
  });

  test('格式是 XXXX-XXXX', () {
    expect(
      RegExp(r'^[0-9A-F]{4}-[0-9A-F]{4}$')
          .hasMatch(SyncService.fingerprintOf(pubA, pubB)),
      isTrue,
    );
  });

  test('公钥变了指纹就变', () {
    const other = 'FkdHVGFx+YcU8Tj6Am/4dQ+t5rZ1qL0m8nJ2kP4sX6c=';
    expect(
      SyncService.fingerprintOf(pubA, pubB) ==
          SyncService.fingerprintOf(pubA, other),
      isFalse,
    );
  });

  test('任一方公钥为空时返回空串', () {
    expect(SyncService.fingerprintOf('', pubB), isEmpty);
    expect(SyncService.fingerprintOf(pubA, ''), isEmpty);
  });
}