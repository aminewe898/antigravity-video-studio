#!/usr/bin/env node
/**
 * Video Studio v3.1 — Syntax-Aware TypeScript AST TSX Linter (`lint_tsx.mjs`)
 * Enforces `style_system.json` mechanically on Remotion TSX files using the real
 * TypeScript compiler AST (not fragile regexes).
 *
 * Checks:
 *  1. Banned JSX components (e.g. SpatialStage, LightSweep, WhipPanCurtain)
 *  2. Banned fonts in fontFamily / font properties (e.g. Segoe UI, Bahnschrift)
 *  3. Off-token color literals (#hex, rgb/rgba, hsl/hsla, CSS named colors) in
 *     style objects and SVG fill/stroke/stopColor attributes.
 */

import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';

const require = createRequire(import.meta.url);
const tsCandidates = [
  'typescript',
  'c:/Users/amine/Downloads/skiedn/video-studio/remotion/node_modules/typescript',
];
let ts = null;
for (const cand of tsCandidates) {
  try {
    ts = require(cand);
    break;
  } catch {}
}
if (!ts) {
  console.error('LINT_ERROR: TypeScript compiler package not found.');
  process.exit(2);
}

const args = process.argv.slice(2);
const styleIdx = args.indexOf('--style');
const tsxIdx = args.indexOf('--tsx');
if (styleIdx === -1 || tsxIdx === -1 || !args[styleIdx + 1] || !args[tsxIdx + 1]) {
  console.error('Usage: node lint_tsx.mjs --style <style_system.json> --tsx <Component.tsx>');
  process.exit(2);
}

const stylePath = path.resolve(args[styleIdx + 1]);
const tsxPath = path.resolve(args[tsxIdx + 1]);
const styleSpec = JSON.parse(fs.readFileSync(stylePath, 'utf8'));
const sourceText = fs.readFileSync(tsxPath, 'utf8');
const sf = ts.createSourceFile(tsxPath, sourceText, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);

// Build allowed hex set (lowercased) from palette
const allowedHex = new Set();
const palette = styleSpec.palette || {};
for (const val of Object.values(palette)) {
  if (typeof val === 'string' && /^#[0-9a-fA-F]{3,8}$/.test(val.trim())) {
    allowedHex.add(val.trim().toLowerCase());
  }
}
if (styleSpec.accent_hex) allowedHex.add(styleSpec.accent_hex.trim().toLowerCase());

const bannedComponents = new Set(styleSpec.banned_components || []);
const bannedFonts = (styleSpec.banned_fonts || []).map((f) => f.toLowerCase());

const COLOR_PROPS = new Set([
  'color', 'backgroundColor', 'borderColor', 'borderTopColor', 'borderBottomColor',
  'borderLeftColor', 'borderRightColor', 'outlineColor', 'fill', 'stroke', 'stopColor',
]);
const CSS_NAMED_COLORS = new Set([
  'black', 'white', 'red', 'green', 'blue', 'yellow', 'cyan', 'magenta', 'lime',
  'orange', 'purple', 'pink', 'gray', 'grey', 'silver', 'gold', 'navy', 'teal', 'aqua',
]);
const HEX_RE = /#[0-9a-fA-F]{3,8}\b/g;
const FUNC_COLOR_RE = /\b(?:rgba?|hsla?)\s*\([^)]*\)/gi;

const violations = [];
function addViolation(node, rule, detail) {
  const { line, character } = sf.getLineAndCharacterOfPosition(node.getStart(sf));
  violations.push({
    file: path.basename(tsxPath),
    line: line + 1,
    col: character + 1,
    rule,
    detail,
  });
}

function checkColorString(node, text, propName) {
  const trimmed = text.trim();
  const lower = trimmed.toLowerCase();
  if (!trimmed || lower === 'none' || lower === 'transparent' || lower === 'inherit' || lower === 'currentcolor') {
    return;
  }
  const hexMatches = trimmed.match(HEX_RE) || [];
  for (const h of hexMatches) {
    if (!allowedHex.has(h.toLowerCase())) {
      addViolation(node, 'OFF_TOKEN_HEX', `${propName} uses off-palette hex '${h}' (allowed: ${[...allowedHex].join(', ')})`);
    }
  }
  const funcMatches = trimmed.match(FUNC_COLOR_RE) || [];
  for (const fn of funcMatches) {
    // Allow transparent black/white rgba only if explicitly permitted via styleSpec.allow_rgba_alpha
    if (!styleSpec.allow_rgba_alpha) {
      addViolation(node, 'OFF_TOKEN_FUNC_COLOR', `${propName} uses raw functional color '${fn}' instead of style.ts token`);
    }
  }
  if (CSS_NAMED_COLORS.has(lower)) {
    addViolation(node, 'OFF_TOKEN_NAMED_COLOR', `${propName} uses raw CSS named color '${trimmed}' instead of style.ts token`);
  }
}

function checkFontString(node, text) {
  const lower = text.toLowerCase();
  for (const bf of bannedFonts) {
    if (lower.includes(bf)) {
      addViolation(node, 'BANNED_FONT', `fontFamily references banned system font '${bf}'`);
    }
  }
}

function visit(node) {
  // 1. Check JSX opening & self-closing elements for banned components and SVG color attrs
  if (ts.isJsxOpeningElement(node) || ts.isJsxSelfClosingElement(node)) {
    const tagName = node.tagName.getText(sf);
    if (bannedComponents.has(tagName)) {
      addViolation(node, 'BANNED_COMPONENT', `Component <${tagName}> is banned by style_system.json`);
    }
    for (const attr of node.attributes.properties) {
      if (ts.isJsxAttribute(attr) && attr.initializer) {
        const attrName = attr.name.getText(sf);
        if (COLOR_PROPS.has(attrName)) {
          if (ts.isStringLiteral(attr.initializer)) {
            checkColorString(attr.initializer, attr.initializer.text, attrName);
          } else if (ts.isJsxExpression(attr.initializer) && attr.initializer.expression && ts.isStringLiteral(attr.initializer.expression)) {
            checkColorString(attr.initializer.expression, attr.initializer.expression.text, attrName);
          }
        }
      }
    }
  }

  // 2. Check object literal properties (inline React styles, border/shadow/background/fontFamily)
  if (ts.isPropertyAssignment(node)) {
    const propName = node.name.getText(sf).replace(/['"]/g, '');
    const init = node.initializer;
    const isStr = ts.isStringLiteral(init) || ts.isNoSubstitutionTemplateLiteral(init);
    if (isStr) {
      if (COLOR_PROPS.has(propName) || propName === 'background' || propName === 'border' || propName === 'borderBottom' || propName === 'borderTop' || propName === 'borderLeft' || propName === 'boxShadow') {
        checkColorString(init, init.text, propName);
      }
      if (propName === 'fontFamily') {
        checkFontString(init, init.text);
      }
    } else if (ts.isTemplateExpression(init)) {
      // Check static spans of template literals for off-token hex or functional colors
      const chunks = [init.head.text, ...init.templateSpans.map((s) => s.literal.text)];
      for (const ch of chunks) {
        if (COLOR_PROPS.has(propName) || propName === 'background' || propName === 'border' || propName === 'boxShadow') {
          checkColorString(init, ch, propName);
        }
      }
    }
  }

  // 3. Check top-level const declarations for off-token hex/font literals (excluding generated style.ts imports)
  if (ts.isVariableDeclaration(node) && node.initializer && ts.isStringLiteral(node.initializer)) {
    const vName = node.name.getText(sf).toLowerCase();
    const val = node.initializer.text;
    if (vName.includes('font')) {
      checkFontString(node.initializer, val);
    } else if (/^#[0-9a-fA-F]{3,8}$/.test(val.trim()) || FUNC_COLOR_RE.test(val)) {
      checkColorString(node.initializer, val, node.name.getText(sf));
    }
  }

  ts.forEachChild(node, visit);
}

visit(sf);

const report = {
  file: tsxPath,
  style_system: stylePath,
  status: violations.length === 0 ? 'PASS' : 'FAIL',
  violation_count: violations.length,
  violations,
};

console.log(JSON.stringify(report, null, 2));
process.exit(violations.length === 0 ? 0 : 1);
