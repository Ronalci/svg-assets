/*
 * Convert a single line of macOS text into an SVG path (outlined).
 *
 * Build:
 *   clang -fmodules-cache-path=/tmp/svg-brand-modules \
 *     -framework AppKit -framework CoreText \
 *     text_to_path_macos.m -o /tmp/text2path
 *
 * Usage:
 *   /tmp/text2path <PostScriptFontName> <size> <tracking> <text> <baseline> <out.path>
 *
 * Example:
 *   /tmp/text2path AvenirNext-DemiBold 60 -2.7 Northstar 60 /tmp/wordmark.path
 *
 * The output is a single normalized path, translated so its ink bounding box
 * starts at (0,0). Wrap it in:
 *   <svg viewBox="0 0 W H"><path fill="currentColor" d="..."/></svg>
 *
 * Check the printed inkWidth / inkHeight and set the viewBox from them.
 */

#import <AppKit/AppKit.h>
#import <CoreText/CoreText.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

static void append_num(FILE *file, CGFloat value) {
  if (fabs(value) < 0.0005) value = 0;
  fprintf(file, "%.3f", value);
}

typedef struct {
  FILE *out;
  int first;
} ApplyContext;

static void apply_element(void *info, const CGPathElement *element) {
  ApplyContext *context = (ApplyContext *)info;
  FILE *out = context->out;
  if (!context->first) fputc(' ', out);
  context->first = 0;

  switch (element->type) {
    case kCGPathElementMoveToPoint:
      fputc('M', out);
      append_num(out, element->points[0].x);
      fputc(' ', out);
      append_num(out, element->points[0].y);
      break;
    case kCGPathElementAddLineToPoint:
      fputc('L', out);
      append_num(out, element->points[0].x);
      fputc(' ', out);
      append_num(out, element->points[0].y);
      break;
    case kCGPathElementAddQuadCurveToPoint:
      fputc('Q', out);
      append_num(out, element->points[0].x);
      fputc(' ', out);
      append_num(out, element->points[0].y);
      fputc(' ', out);
      append_num(out, element->points[1].x);
      fputc(' ', out);
      append_num(out, element->points[1].y);
      break;
    case kCGPathElementAddCurveToPoint:
      fputc('C', out);
      append_num(out, element->points[0].x);
      fputc(' ', out);
      append_num(out, element->points[0].y);
      fputc(' ', out);
      append_num(out, element->points[1].x);
      fputc(' ', out);
      append_num(out, element->points[1].y);
      fputc(' ', out);
      append_num(out, element->points[2].x);
      fputc(' ', out);
      append_num(out, element->points[2].y);
      break;
    case kCGPathElementCloseSubpath:
      fputc('Z', out);
      break;
  }
}

int main(int argc, char **argv) {
  if (argc != 7) {
    fprintf(stderr,
            "usage: %s <font> <size> <tracking> <text> <baseline> <out.path>\n",
            argv[0]);
    return 2;
  }

  @autoreleasepool {
    NSString *fontName = [NSString stringWithUTF8String:argv[1]];
    double size = atof(argv[2]);
    double tracking = atof(argv[3]);
    NSString *text = [NSString stringWithUTF8String:argv[4]];
    double baseline = atof(argv[5]);
    const char *outPath = argv[6];

    CTFontRef font = CTFontCreateWithName((__bridge CFStringRef)fontName, size, NULL);
    NSMutableAttributedString *string =
        [[NSMutableAttributedString alloc] initWithString:text];
    NSRange all = NSMakeRange(0, string.length);
    [string addAttribute:(__bridge NSString *)kCTFontAttributeName
                   value:(__bridge id)font
                   range:all];
    if (tracking != 0) {
      [string addAttribute:(__bridge NSString *)kCTKernAttributeName
                     value:@(tracking)
                     range:all];
    }

    CTLineRef line =
        CTLineCreateWithAttributedString((__bridge CFAttributedStringRef)string);
    CFArrayRef runs = CTLineGetGlyphRuns(line);
    CGMutablePathRef combined = CGPathCreateMutable();

    for (CFIndex runIndex = 0; runIndex < CFArrayGetCount(runs); runIndex++) {
      CTRunRef run = (CTRunRef)CFArrayGetValueAtIndex(runs, runIndex);
      CFIndex count = CTRunGetGlyphCount(run);
      if (count == 0) continue;

      CGGlyph *glyphs = calloc((size_t)count, sizeof(CGGlyph));
      CGPoint *positions = calloc((size_t)count, sizeof(CGPoint));
      CTRunGetGlyphs(run, CFRangeMake(0, count), glyphs);
      CTRunGetPositions(run, CFRangeMake(0, count), positions);
      CTFontRef runFont = (CTFontRef)CFDictionaryGetValue(
          CTRunGetAttributes(run), kCTFontAttributeName);

      for (CFIndex index = 0; index < count; index++) {
        CGPathRef glyphPath = CTFontCreatePathForGlyph(runFont, glyphs[index], NULL);
        if (!glyphPath) continue;
        CGAffineTransform transform =
            CGAffineTransformMake(1, 0, 0, -1, positions[index].x,
                                  baseline - positions[index].y);
        CGPathRef placed =
            CGPathCreateCopyByTransformingPath(glyphPath, &transform);
        CGPathAddPath(combined, NULL, placed);
        CGPathRelease(placed);
        CGPathRelease(glyphPath);
      }
      free(glyphs);
      free(positions);
    }

    CGRect box = CGPathGetPathBoundingBox(combined);
    CGAffineTransform normalize =
        CGAffineTransformMakeTranslation(-box.origin.x, -box.origin.y);
    CGPathRef normalized =
        CGPathCreateCopyByTransformingPath(combined, &normalize);

    FILE *out = fopen(outPath, "w");
    if (!out) {
      perror("fopen");
      return 1;
    }
    ApplyContext context = {out, 1};
    CGPathApply(normalized, &context, apply_element);
    fputc('\n', out);
    fclose(out);

    CGFloat ascent = 0, descent = 0, leading = 0;
    double lineWidth = CTLineGetTypographicBounds(line, &ascent, &descent, &leading);
    CFStringRef postScriptName = CTFontCopyPostScriptName(font);
    fprintf(stdout,
            "font=%s lineWidth=%.3f inkWidth=%.3f inkHeight=%.3f "
            "ascent=%.3f descent=%.3f\n",
            [(__bridge NSString *)postScriptName UTF8String], lineWidth,
            box.size.width, box.size.height, ascent, descent);
    CFRelease(postScriptName);

    CGPathRelease(normalized);
    CGPathRelease(combined);
    CFRelease(line);
    CFRelease(font);
  }
  return 0;
}
