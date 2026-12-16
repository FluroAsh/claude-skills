// Print an OpenAPI schema's fields: `*` = required, type, constraints and the first line of each description.
// Usage: node spec-fields.mjs <spec root> <schema.yaml relative to root>...
// js-yaml comes from a web-monorepo pnpm store ($WEB_MONOREPO, else ~/workspaces/web-monorepo), so nothing needs installing.
import fs from 'node:fs'
import path from 'node:path'

const repos = [process.env.WEB_MONOREPO, path.join(process.env.HOME, 'workspaces/web-monorepo')].filter(Boolean)
const store = repos.map(repo => path.join(repo, 'node_modules/.pnpm')).find(dir => fs.existsSync(dir))
const jsYamlDir = store && fs.readdirSync(store).filter(d => d.startsWith('js-yaml@4')).sort().pop()
if (!jsYamlDir) {
  console.error(`js-yaml@4 not found in ${repos.join(' or ')}: set WEB_MONOREPO to a web-monorepo checkout and run pnpm i there`)
  process.exit(1)
}
const { default: yaml } = await import(path.join(store, jsYamlDir, 'node_modules/js-yaml/dist/js-yaml.mjs'))

const load = file => yaml.load(fs.readFileSync(file, 'utf8'))

// Resolves `other.yaml#/components/schemas/Foo` (or `#/Foo` in the same file) to the schema and its folder.
function resolveRef(ref, dir, currentFile) {
  const [filePart, pointer = ''] = ref.split('#')
  const file = filePart ? path.resolve(dir, filePart) : currentFile
  let target = load(file)
  for (const key of pointer.split('/').filter(Boolean)) target = target?.[key.replace(/~1/g, '/').replace(/~0/g, '~')]
  const name = pointer ? pointer.split('/').pop() : path.basename(file, '.yaml')
  return { target, name, dir: path.dirname(file), file }
}

function typeOf(schema, dir, file) {
  if (!schema) return '?'
  if (schema.$ref) {
    let name = path.basename(schema.$ref.split('#')[0] || schema.$ref.split('/').pop(), '.yaml')
    try {
      const ref = resolveRef(schema.$ref, dir, file)
      name = ref.name
      const { target } = ref
      if (target?.enum) return `${name}(${target.enum.join('|')})`
      if (target?.type === 'array') return `${typeOf(target.items, ref.dir, ref.file)}[]`
      if (target?.type && target.type !== 'object' && !target.properties) return target.type + (target.format ? `:${target.format}` : '')
    } catch {
      // An unreadable ref still prints its name.
    }
    return name
  }
  if (schema.allOf) return schema.allOf.map(s => typeOf(s, dir, file)).join(' & ')
  if (schema.oneOf) return schema.oneOf.map(s => typeOf(s, dir, file)).join(' | ')
  if (schema.type === 'array') return `${typeOf(schema.items, dir, file)}[]`
  if (schema.enum) return schema.enum.join('|')
  const constraints = ['minimum', 'maximum', 'minLength', 'maxLength', 'default']
    .filter(key => schema[key] !== undefined)
    .map(key => `${key}=${schema[key]}`)
  if (schema.nullable) constraints.push('nullable')
  if (schema.deprecated) constraints.push('deprecated')
  const type = schema.type + (schema.format ? `:${schema.format}` : '')
  return constraints.length ? `${type} [${constraints.join(',')}]` : type
}

// Prints a schema's own fields, then the fields of every base it extends through allOf.
function printFields(schema, dir, file, seen = new Set()) {
  for (const part of schema.allOf ?? [schema]) {
    if (part.$ref) {
      const ref = resolveRef(part.$ref, dir, file)
      const key = `${ref.file}#${ref.name}`
      console.log(`  (extends ${ref.name})`)
      if (ref.target && !seen.has(key)) printFields(ref.target, ref.dir, ref.file, seen.add(key))
      continue
    }
    const required = new Set(part.required ?? [])
    for (const [name, field] of Object.entries(part.properties ?? {})) {
      const note = field.description ? `  // ${String(field.description).replace(/\s+/g, ' ').slice(0, 140)}` : ''
      console.log(`  ${required.has(name) ? '*' : ' '}${name}: ${typeOf(field, dir, file)}${note}`)
    }
  }
}

const [root, ...files] = process.argv.slice(2)
if (!root || files.length === 0) {
  console.error('Usage: node spec-fields.mjs <spec root> <schema.yaml>...')
  process.exit(1)
}
for (const relative of files) {
  const file = path.resolve(root, relative)
  const schema = load(file)
  const summary = schema.description ? `  — ${String(schema.description).split('\n')[0].slice(0, 160)}` : ''
  console.log(`## ${relative}${summary}`)
  printFields(schema, path.dirname(file), file)
}
