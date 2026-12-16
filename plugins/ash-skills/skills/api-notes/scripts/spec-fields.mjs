// Print an OpenAPI schema's fields: `*` = required, type, constraints and the first line of each description.
// Usage: node spec-fields.mjs <spec root> <schema.yaml relative to root>...
// shortcut: a skill-local script per the workspaces "deterministic tooling goes in dave-cli" rule; move to a `mega` command if it gets reused.
import fs from 'node:fs'
import path from 'node:path'

// js-yaml from web-monorepo's pnpm store, so nothing needs installing.
const store = path.join(process.env.HOME, 'workspaces/web-monorepo/node_modules/.pnpm')
const jsYamlDir = fs.readdirSync(store).filter(d => d.startsWith('js-yaml@4')).sort().pop()
if (!jsYamlDir) throw new Error(`js-yaml@4 not found in ${store}: run pnpm i in web-monorepo`)
const { default: yaml } = await import(path.join(store, jsYamlDir, 'node_modules/js-yaml/dist/js-yaml.mjs'))

const load = file => yaml.load(fs.readFileSync(file, 'utf8'))

function typeOf(schema, dir) {
  if (!schema) return '?'
  if (schema.$ref) {
    const file = path.resolve(dir, schema.$ref)
    const name = path.basename(file, '.yaml')
    try {
      const target = load(file)
      if (target.enum) return `${name}(${target.enum.join('|')})`
      if (target.type && target.type !== 'object' && !target.properties) return target.type + (target.format ? `:${target.format}` : '')
    } catch {
      // An unreadable ref still prints its name.
    }
    return name
  }
  if (schema.allOf) return schema.allOf.map(s => typeOf(s, dir)).join(' & ')
  if (schema.oneOf) return schema.oneOf.map(s => typeOf(s, dir)).join(' | ')
  if (schema.type === 'array') return `${typeOf(schema.items, dir)}[]`
  if (schema.enum) return schema.enum.join('|')
  const constraints = ['minimum', 'maximum', 'minLength', 'maxLength', 'default']
    .filter(key => schema[key] !== undefined)
    .map(key => `${key}=${schema[key]}`)
  if (schema.nullable) constraints.push('nullable')
  if (schema.deprecated) constraints.push('deprecated')
  const type = schema.type + (schema.format ? `:${schema.format}` : '')
  return constraints.length ? `${type} [${constraints.join(',')}]` : type
}

const [root, ...files] = process.argv.slice(2)
if (!root || files.length === 0) {
  console.error('Usage: node spec-fields.mjs <spec root> <schema.yaml>...')
  process.exit(1)
}
for (const relative of files) {
  const file = path.resolve(root, relative)
  const schema = load(file)
  const dir = path.dirname(file)
  const summary = schema.description ? `  — ${String(schema.description).split('\n')[0].slice(0, 160)}` : ''
  console.log(`## ${relative}${summary}`)
  for (const part of schema.allOf ?? [schema]) {
    if (part.$ref) {
      console.log(`  (extends ${path.basename(part.$ref, '.yaml')})`)
      continue
    }
    const required = new Set(part.required ?? [])
    for (const [name, field] of Object.entries(part.properties ?? {})) {
      const note = field.description ? `  // ${String(field.description).replace(/\s+/g, ' ').slice(0, 140)}` : ''
      console.log(`  ${required.has(name) ? '*' : ' '}${name}: ${typeOf(field, dir)}${note}`)
    }
  }
}
