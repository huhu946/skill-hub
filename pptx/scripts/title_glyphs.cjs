/** Place explicitly designed, editable display-title glyphs. */
function addGlyphTitle(slide, glyphs, defaults = {}) {
  if (!Array.isArray(glyphs) || glyphs.length === 0) {
    throw new TypeError('Provide a non-empty list of individually designed glyphs');
  }
  for (const [index, glyph] of glyphs.entries()) {
    const g = { ...defaults, ...glyph };
    if (typeof g.char !== 'string' || Array.from(g.char).length !== 1) {
      throw new TypeError('Each item must contain exactly one Unicode character');
    }
    for (const key of ['x', 'y', 'w', 'h', 'size']) {
      if (!Number.isFinite(g[key])) throw new TypeError('Missing numeric ' + key);
    }
    if (g.w <= 0 || g.h <= 0 || g.size <= 0 || !g.font || !/^[0-9a-f]{6}$/i.test(g.color || '')) {
      throw new TypeError('Invalid glyph size, font or color');
    }
    const opts = {
      x: g.x, y: g.y, w: g.w, h: g.h,
      fontFace: g.font, fontSize: g.size, color: g.color,
      margin: 0, align: 'center', valign: 'mid', bold: !!g.bold,
      rotate: g.rotate || 0, breakLine: false,
      objectName: 'Display glyph ' + (index + 1)
    };
    if (g.echo) {
      slide.addText(g.char, {
        ...opts, x: opts.x + (g.echo.dx || 0), y: opts.y + (g.echo.dy || 0),
        color: g.echo.color, objectName: 'Glyph echo ' + (index + 1)
      });
    }
    slide.addText(g.char, opts);
  }
}
module.exports = { addGlyphTitle };

