// Met l'icône et le nom de StageFactory dans l'exécutable Windows de la fenêtre (Electron), sans Windows ni Wine (bibliothèque resedit, en JavaScript pur).
// NODE_PATH=pack/el-src/node_modules node tools/exe-icon.js <exe> <icone.ico> <version>
const fs = require('fs'), RE = require('resedit'), PE = require('pe-library');
const [exe, ico, ver] = process.argv.slice(2), v = ver.split('.').map(Number); while (v.length < 4) v.push(0);
const pe = PE.NtExecutable.from(fs.readFileSync(exe), { ignoreCert: true }), res = PE.NtExecutableResource.from(pe);
const icon = RE.Data.IconFile.from(fs.readFileSync(ico)), groups = RE.Resource.IconGroupEntry.fromEntries(res.entries);
if (!groups.length) throw new Error('aucune icône dans ' + exe);
RE.Resource.IconGroupEntry.replaceIconsForResource(res.entries, groups[0].id, groups[0].lang, icon.icons.map(i => i.data));
const vi = RE.Resource.VersionInfo.fromEntries(res.entries)[0], langs = vi.getAllLanguagesForStringValues();
vi.setFileVersion(v[0], v[1], v[2], v[3]); vi.setProductVersion(v[0], v[1], v[2], v[3]);
for (const l of langs) vi.setStringValues(l, { ProductName: 'StageFactory', FileDescription: 'StageFactory', CompanyName: 'Benjamin Ducrot', LegalCopyright: 'Benjamin Ducrot', OriginalFilename: 'StageFactory.exe', InternalName: 'StageFactory', FileVersion: ver, ProductVersion: ver });
vi.outputToResourceEntries(res.entries); res.outputResource(pe); fs.writeFileSync(exe, Buffer.from(pe.generate()));
console.log('icône et nom posés :', exe, '(' + icon.icons.length + ' tailles)');
