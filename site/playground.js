// 🍅 ブラウザ用ミニ実行系（入れる前に試すための抜粋版）
// 本体（asl）とは別で、基本構文とよく使う組み込みだけを扱う。
"use strict";

const KEYWORDS = new Set([
  "say", "add", "if", "else", "repeat", "while", "recipe", "serve",
  "ask", "try", "rescue", "break", "continue", "import", "true", "false",
]);

function tokenize(source) {
  const tokens = [];
  let i = 0;
  let line = 1;
  while (i < source.length) {
    const ch = source[i];
    if (ch === "\n") { line++; i++; continue; }
    if (/\s/.test(ch)) { i++; continue; }
    if (ch === "#") { while (i < source.length && source[i] !== "\n") i++; continue; }
    if (ch === '"') {
      let value = "";
      i++;
      while (i < source.length && source[i] !== '"') {
        if (source[i] === "\\" && i + 1 < source.length) {
          const next = source[++i];
          value += { n: "\n", t: "\t", '"': '"', "\\": "\\" }[next] ?? next;
          i++;
        } else { value += source[i++]; }
      }
      if (i >= source.length) throw new Error(`line ${line}: 文字列が閉じていません`);
      i++;
      tokens.push({ type: "string", value, line });
      continue;
    }
    if (/[0-9]/.test(ch)) {
      let text = "";
      while (i < source.length && /[0-9.]/.test(source[i])) text += source[i++];
      tokens.push({ type: "number", value: Number(text), line });
      continue;
    }
    if (/[A-Za-z_]/.test(ch)) {
      let text = "";
      while (i < source.length && /[A-Za-z0-9_]/.test(source[i])) text += source[i++];
      tokens.push({ type: KEYWORDS.has(text) ? text : "ident", value: text, line });
      continue;
    }
    const two = source.slice(i, i + 2);
    if (["==", "!=", "<=", ">="].includes(two)) {
      tokens.push({ type: two, value: two, line }); i += 2; continue;
    }
    if ("+-*/%()=<>;{},[]:".includes(ch)) {
      tokens.push({ type: ch, value: ch, line }); i++; continue;
    }
    throw new Error(`line ${line}: 使えない文字 '${ch}' があります`);
  }
  tokens.push({ type: "eof", value: "", line });
  return tokens;
}

class Parser {
  constructor(tokens) { this.tokens = tokens; this.pos = 0; }
  peek() { return this.tokens[this.pos]; }
  take() { return this.tokens[this.pos++]; }
  at(type) { return this.peek().type === type; }
  expect(type, message) {
    if (!this.at(type)) {
      throw new Error(`line ${this.peek().line}: ${message}`);
    }
    return this.take();
  }
  parse() {
    const body = [];
    while (!this.at("eof")) body.push(this.statement());
    return body;
  }
  block() {
    this.expect("{", "'{' が必要です");
    const body = [];
    while (!this.at("}")) {
      if (this.at("eof")) throw new Error("'}' が必要です");
      body.push(this.statement());
    }
    this.take();
    return body;
  }
  statement() {
    const token = this.peek();
    if (this.at("say")) {
      this.take();
      const value = this.expression();
      this.expect(";", "';' が必要です");
      return { kind: "say", value, line: token.line };
    }
    if (this.at("add")) {
      this.take();
      const name = this.expect("ident", "add の後に変数名が必要です").value;
      this.expect("=", "変数名の後に '=' が必要です");
      const value = this.expression();
      this.expect(";", "';' が必要です");
      return { kind: "add", name, value, line: token.line };
    }
    if (this.at("if")) {
      this.take();
      const condition = this.expression();
      const thenBody = this.block();
      let elseBody = null;
      if (this.at("else")) { this.take(); elseBody = this.block(); }
      return { kind: "if", condition, thenBody, elseBody, line: token.line };
    }
    if (this.at("repeat")) {
      this.take();
      const count = this.expression();
      return { kind: "repeat", count, body: this.block(), line: token.line };
    }
    if (this.at("while")) {
      this.take();
      const condition = this.expression();
      return { kind: "while", condition, body: this.block(), line: token.line };
    }
    if (this.at("recipe")) {
      this.take();
      const name = this.expect("ident", "recipe の後に名前が必要です").value;
      this.expect("(", "レシピ名の後に '(' が必要です");
      const params = [];
      if (!this.at(")")) {
        params.push(this.expect("ident", "引数には名前が必要です").value);
        while (this.at(",")) {
          this.take();
          params.push(this.expect("ident", "引数には名前が必要です").value);
        }
      }
      this.expect(")", "')' が必要です");
      return { kind: "recipe", name, params, body: this.block(), line: token.line };
    }
    if (this.at("serve")) {
      this.take();
      const value = this.expression();
      this.expect(";", "';' が必要です");
      return { kind: "serve", value, line: token.line };
    }
    if (this.at("try")) {
      this.take();
      const body = this.block();
      this.expect("rescue", "try のブロックの後に rescue が必要です");
      let errorName = null;
      if (this.at("ident")) errorName = this.take().value;
      return { kind: "try", body, errorName, rescueBody: this.block(), line: token.line };
    }
    if (this.at("break") || this.at("continue")) {
      this.take();
      this.expect(";", "';' が必要です");
      return { kind: token.type, line: token.line };
    }
    if (this.at("import")) {
      throw new Error(
        `line ${token.line}: import はプレイグラウンドでは使えません`);
    }
    if (this.at("ident")) {
      const name = this.take().value;
      if (this.at("=")) {
        this.take();
        const value = this.expression();
        this.expect(";", "';' が必要です");
        return { kind: "assign", name, value, line: token.line };
      }
      if (this.at("[")) {
        // 💡 添字代入は名前[添字] = 値; の形だけ扱う
        this.take();
        const index = this.expression();
        this.expect("]", "']' が必要です");
        this.expect("=", "要素の書き換えには '=' が必要です");
        const value = this.expression();
        this.expect(";", "';' が必要です");
        return { kind: "indexAssign", name, index, value, line: token.line };
      }
      if (this.at("(")) {
        this.pos--;
        const call = this.expression();
        this.expect(";", "';' が必要です");
        return { kind: "expr", value: call, line: token.line };
      }
      throw new Error(`line ${token.line}: '${name}' の後に '=' か '(' が必要です`);
    }
    throw new Error(
      `line ${token.line}: 文は say / add / 代入 / 呼び出し / if / ` +
      "repeat / recipe / serve / try / while から始めてください");
  }
  expression() { return this.comparison(); }
  comparison() {
    let node = this.additive();
    while (["==", "!=", "<", "<=", ">", ">="].includes(this.peek().type)) {
      const op = this.take();
      node = { kind: "binary", op: op.type, left: node,
               right: this.additive(), line: op.line };
    }
    return node;
  }
  additive() {
    let node = this.multiplicative();
    while (this.at("+") || this.at("-")) {
      const op = this.take();
      node = { kind: "binary", op: op.type, left: node,
               right: this.multiplicative(), line: op.line };
    }
    return node;
  }
  multiplicative() {
    let node = this.factor();
    while (this.at("*") || this.at("/") || this.at("%")) {
      const op = this.take();
      node = { kind: "binary", op: op.type, left: node,
               right: this.factor(), line: op.line };
    }
    return node;
  }
  factor() {
    const token = this.peek();
    if (this.at("-")) {
      this.take();
      return { kind: "negate", value: this.factor(), line: token.line };
    }
    let node = this.primary();
    while (this.at("[")) {
      this.take();
      const index = this.expression();
      this.expect("]", "']' が必要です");
      node = { kind: "index", target: node, index, line: token.line };
    }
    return node;
  }
  primary() {
    const token = this.take();
    if (token.type === "number" || token.type === "string") {
      return { kind: "literal", value: token.value, line: token.line };
    }
    if (token.type === "true") return { kind: "literal", value: true, line: token.line };
    if (token.type === "false") return { kind: "literal", value: false, line: token.line };
    if (token.type === "ask") {
      const question = this.expression();
      return { kind: "ask", question, line: token.line };
    }
    if (token.type === "ident") {
      if (this.at("(")) {
        this.take();
        const args = [];
        if (!this.at(")")) {
          args.push(this.expression());
          while (this.at(",")) { this.take(); args.push(this.expression()); }
        }
        this.expect(")", "')' が必要です");
        return { kind: "call", name: token.value, args, line: token.line };
      }
      return { kind: "ident", name: token.value, line: token.line };
    }
    if (token.type === "(") {
      const value = this.expression();
      this.expect(")", "')' が必要です");
      return value;
    }
    if (token.type === "[") {
      const items = [];
      if (!this.at("]")) {
        items.push(this.expression());
        while (this.at(",")) { this.take(); items.push(this.expression()); }
      }
      this.expect("]", "']' が必要です");
      return { kind: "list", items, line: token.line };
    }
    if (token.type === "{") {
      const entries = [];
      if (!this.at("}")) {
        for (;;) {
          const key = this.expect("string", "辞書のキーは文字列で書いてください").value;
          this.expect(":", "キーの後に ':' が必要です");
          entries.push([key, this.expression()]);
          if (!this.at(",")) break;
          this.take();
        }
      }
      this.expect("}", "'}' が必要です");
      return { kind: "dict", entries, line: token.line };
    }
    throw new Error(`line ${token.line}: 式が必要です`);
  }
}

function display(value) {
  if (typeof value === "boolean") return value ? "true" : "false";
  if (Array.isArray(value)) {
    return "[" + value.map((item) =>
      typeof item === "string" ? JSON.stringify(item) : display(item)
    ).join(", ") + "]";
  }
  if (value && typeof value === "object") {
    return "{" + Object.entries(value).map(([key, item]) =>
      `${JSON.stringify(key)}: ` +
      (typeof item === "string" ? JSON.stringify(item) : display(item))
    ).join(", ") + "}";
  }
  return String(value);
}

class ServeSignal { constructor(value) { this.value = value; } }
class BreakSignal {}
class ContinueSignal {}

const BUILTINS = {
  upper: (s) => String(s).toUpperCase(),
  lower: (s) => String(s).toLowerCase(),
  trim: (s) => String(s).trim(),
  count: (v) => (typeof v === "string" || Array.isArray(v)) ? v.length
    : Object.keys(v).length,
  push: (list, value) => { list.push(value); return list; },
  pop: (list) => list.pop(),
  keys: (dict) => Object.keys(dict),
  values: (dict) => Object.values(dict),
  has: (dict, key) => Object.prototype.hasOwnProperty.call(dict, key),
  remove: (dict, key) => { const v = dict[key]; delete dict[key]; return v; },
  sort: (list) => [...list].sort((a, b) => (a < b ? -1 : a > b ? 1 : 0)),
  reverse: (v) => typeof v === "string"
    ? [...v].reverse().join("") : [...v].reverse(),
  join: (list, sep = "") => list.map(display).join(sep),
  split: (s, sep) => String(s).split(sep),
  replace: (s, from, to) => String(s).split(from).join(to),
  contains: (v, part) => Array.isArray(v) ? v.includes(part)
    : String(v).includes(part),
  starts_with: (s, prefix) => String(s).startsWith(prefix),
  ends_with: (s, suffix) => String(s).endsWith(suffix),
  abs: Math.abs, floor: Math.floor, ceil: Math.ceil, sqrt: Math.sqrt,
  round: (v) => Math.round(v),
  min: (...args) => Math.min(...args.flat()),
  max: (...args) => Math.max(...args.flat()),
  random: () => Math.random(),
  type_of: (v) => Array.isArray(v) ? "list"
    : v === null ? "none" : typeof v === "object" ? "dict" : typeof v,
  text: (v) => display(v),
  number: (v) => Number(v),
};

function runPlayground(source, inputs = []) {
  const program = new Parser(tokenize(source)).parse();
  const output = [];
  const recipes = new Map();
  const globals = new Map();
  const queue = [...inputs];
  let steps = 0;

  function lookup(env, name, line) {
    if (env.has(name)) return env.get(name);
    if (globals.has(name)) return globals.get(name);
    throw new Error(`line ${line}: 変数 '${name}' は定義されていません`);
  }

  function value(node, env) {
    if (++steps > 200000) throw new Error("実行が長すぎます（上限を超えました）");
    switch (node.kind) {
      case "literal": return node.value;
      case "list": return node.items.map((item) => value(item, env));
      case "dict": {
        const dict = {};
        for (const [key, item] of node.entries) dict[key] = value(item, env);
        return dict;
      }
      case "ident": return lookup(env, node.name, node.line);
      case "ask": {
        value(node.question, env);
        if (!queue.length) {
          throw new Error(`line ${node.line}: 入力がありません（入力欄に書いてください）`);
        }
        return queue.shift();
      }
      case "negate": return -value(node.value, env);
      case "index": {
        const target = value(node.target, env);
        const index = value(node.index, env);
        if (Array.isArray(target) || typeof target === "string") {
          if (index < 0 || index >= target.length) {
            throw new Error(`line ${node.line}: 添字 ${index} は範囲外です`);
          }
          return target[index];
        }
        if (!(index in target)) {
          throw new Error(`line ${node.line}: キー '${index}' は辞書にありません`);
        }
        return target[index];
      }
      case "binary": {
        const left = value(node.left, env);
        const right = value(node.right, env);
        switch (node.op) {
          case "+":
            return (typeof left === "string" || typeof right === "string")
              ? display(left) + display(right) : left + right;
          case "-": return left - right;
          case "*": return left * right;
          case "/":
            if (right === 0) {
              throw new Error(`line ${node.line}: 0 で割ることはできません`);
            }
            return left / right;
          case "%": return left % right;
          case "==": return JSON.stringify(left) === JSON.stringify(right);
          case "!=": return JSON.stringify(left) !== JSON.stringify(right);
          case "<": return left < right;
          case "<=": return left <= right;
          case ">": return left > right;
          case ">=": return left >= right;
        }
        break;
      }
      case "call": {
        const args = node.args.map((arg) => value(arg, env));
        if (recipes.has(node.name)) {
          const recipe = recipes.get(node.name);
          if (args.length !== recipe.params.length) {
            throw new Error(
              `line ${node.line}: レシピ '${node.name}' の引数は ` +
              `${recipe.params.length} 個ですが、${args.length} 個渡されています`);
          }
          const local = new Map(
            recipe.params.map((param, i) => [param, args[i]]));
          try {
            executeAll(recipe.body, local);
          } catch (signal) {
            if (signal instanceof ServeSignal) return signal.value;
            throw signal;
          }
          return null;
        }
        if (node.name in BUILTINS) return BUILTINS[node.name](...args);
        throw new Error(
          `line ${node.line}: レシピ '${node.name}' は定義されていません`);
      }
    }
    throw new Error(`line ${node.line}: 式を評価できません`);
  }

  function executeAll(body, env) {
    for (const statement of body) execute(statement, env);
  }

  function execute(node, env) {
    if (++steps > 200000) throw new Error("実行が長すぎます（上限を超えました）");
    switch (node.kind) {
      case "say": output.push(display(value(node.value, env))); return;
      case "add": {
        if (env.has(node.name)) {
          throw new Error(
            `line ${node.line}: 変数 '${node.name}' はすでに定義されています`);
        }
        env.set(node.name, value(node.value, env));
        return;
      }
      case "assign": {
        const assigned = value(node.value, env);
        if (env.has(node.name) || !globals.has(node.name)) {
          if (!env.has(node.name) && env !== globals) {
            throw new Error(
              `line ${node.line}: 変数 '${node.name}' は定義されていません`);
          }
          env.set(node.name, assigned);
        } else {
          env.set(node.name, assigned);
        }
        return;
      }
      case "indexAssign": {
        const target = lookup(env, node.name, node.line);
        target[value(node.index, env)] = value(node.value, env);
        return;
      }
      case "if": {
        const condition = value(node.condition, env);
        if (typeof condition !== "boolean") {
          throw new Error(`line ${node.line}: 条件は true / false で書いてください`);
        }
        executeAll(condition ? node.thenBody : (node.elseBody || []), env);
        return;
      }
      case "repeat": {
        const count = value(node.count, env);
        for (let i = 0; i < count; i++) {
          try { executeAll(node.body, env); }
          catch (signal) {
            if (signal instanceof BreakSignal) break;
            if (signal instanceof ContinueSignal) continue;
            throw signal;
          }
        }
        return;
      }
      case "while": {
        while (value(node.condition, env) === true) {
          try { executeAll(node.body, env); }
          catch (signal) {
            if (signal instanceof BreakSignal) break;
            if (signal instanceof ContinueSignal) continue;
            throw signal;
          }
        }
        return;
      }
      case "recipe": recipes.set(node.name, node); return;
      case "serve": throw new ServeSignal(value(node.value, env));
      case "try": {
        try { executeAll(node.body, env); }
        catch (error) {
          if (error instanceof ServeSignal ||
              error instanceof BreakSignal ||
              error instanceof ContinueSignal) throw error;
          const local = new Map(env);
          if (node.errorName) local.set(node.errorName, error.message);
          executeAll(node.rescueBody, local);
        }
        return;
      }
      case "break": throw new BreakSignal();
      case "continue": throw new ContinueSignal();
      case "expr": value(node.value, env); return;
    }
  }

  executeAll(program, globals);
  return output;
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { runPlayground, tokenize };
}
