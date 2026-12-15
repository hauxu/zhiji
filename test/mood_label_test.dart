import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:goalday/data/models.dart';
import 'package:goalday/pages/journal_page.dart';

void main() {
  group('心情文案与图标', () {
    test('每个心情都有非空且唯一的文案', () {
      final labels = Mood.values.map(moodLabel).toList();
      expect(labels.every((l) => l.trim().isNotEmpty), isTrue);
      expect(labels.toSet().length, Mood.values.length);
    });

    test('文案与枚举语义对齐（回归：选专注显示感恩的心）', () {
      expect(moodLabel(Mood.focused), '十分专注');
      expect(moodLabel(Mood.grateful), '心怀感恩');
      expect(moodLabel(Mood.energetic), '精力充沛');
      expect(moodLabel(Mood.moved), '心生感动');
      expect(moodLabel(Mood.gloomy), '闷闷不乐');
    });

    test('图标一一对应，不重复', () {
      final icons = Mood.values.map(moodIcon).toSet();
      expect(icons.length, Mood.values.length);
      expect(moodIcon(Mood.focused), Icons.center_focus_strong_rounded);
      expect(moodIcon(Mood.energetic), Icons.bolt_rounded);
      expect(moodIcon(Mood.moved), Icons.volunteer_activism_rounded);
    });

    test('未选心情时文案为空，不渲染徽标', () {
      expect(moodLabel(null), '');
    });
  });
}
