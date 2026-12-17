const fs=require('fs'),path=require('path'),crypto=require('crypto'),assert=require('assert');
const args=process.argv.slice(2);if(args.length!==3)throw Error('Usage: node decode-export.cjs SOURCE_ROOT NEW_OUTPUT_DIRECTORY PARSER_MODULE_DIRECTORY');
const parserRoot=path.resolve(args[2]);
const {parsePdb,tableRows,parseAnlz,RekordboxPdb}=require(parserRoot);
const root=fs.realpathSync(args[0]);const out=path.resolve(args[1]);assert(!out.startsWith(root+'/')&&out!==root,'Output must be outside the original export');assert(!fs.existsSync(out),'Choose a new output directory');fs.mkdirSync(out,{recursive:true});const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const write=(n,x)=>fs.writeFileSync(path.join(out,n),JSON.stringify(x,null,2)+'\n');
function walk(p){return fs.readdirSync(p,{withFileTypes:true}).sort((a,b)=>a.name.localeCompare(b.name)).flatMap(e=>e.isDirectory()?walk(path.join(p,e.name)):[path.join(p,e.name)]);}
const sourceFiles=walk(root);const before=sourceFiles.map(p=>({path:p,relative_path:path.relative(root,p),bytes:fs.statSync(p).size,sha256:sha(fs.readFileSync(p))}));
// Preserve all original metadata/analysis/art/settings bytes, including opaque fields.
for(const f of before.filter(x=>x.relative_path.startsWith('PIONEER/'))){const dest=path.join(out,'preserved',f.relative_path);fs.mkdirSync(path.dirname(dest),{recursive:true});fs.copyFileSync(f.path,dest);assert.equal(sha(fs.readFileSync(dest)),f.sha256);}
fs.mkdirSync(path.join(out,'parser-source'),{recursive:true});for(const n of ['package.json','LICENSE','lib/RekordboxPdb.js','lib/RekordboxAnlz.js','lib/index.js'])fs.copyFileSync(path.join(parserRoot,n),path.join(out,'parser-source',path.basename(n)));
function clean(o,depth=0){if(o==null||typeof o!=='object')return o;if(o instanceof Uint8Array)return {hex:Buffer.from(o).toString('hex')};if(Array.isArray(o))return o.map(v=>clean(v,depth+1));if(o.constructor?.name==='DeviceSqlString')return o.body.text;if(depth>10)throw Error('Depth');const r={};for(const k of Object.keys(o)){if(['_io','_root','_parent'].includes(k)||k.startsWith('_m_')||k.startsWith('_raw'))continue;r[k]=clean(o[k],depth+1);}for(const [k,d] of Object.entries(Object.getOwnPropertyDescriptors(Object.getPrototypeOf(o)||{})))if(d.get&&!k.startsWith('_'))r[k]=clean(o[k],depth+1);return r;}
const pdbBytes=fs.readFileSync(path.join(root,'PIONEER/rekordbox/export.pdb')),db=parsePdb(pdbBytes),tables={},tableSummary=[];
for(const t of db.tables){const rs=[...tableRows(t)];tables[t.type]=rs.filter(Boolean);tableSummary.push({type:t.type,name:RekordboxPdb.PageType[t.type],present_rows:rs.length,decoded_rows:rs.filter(Boolean).length});}
write('database-tables.json',Object.fromEntries(Object.entries(tables).map(([k,rs])=>[RekordboxPdb.PageType[k]||k,rs.map(r=>clean(r))])));
const strings={};for(const type of [1,2,3,4,5,6,13])strings[type]=new Map(tables[type].map(r=>[r.id,clean(r)]));
const audioPaths=new Set(),tracks=[];let basicChecks=0,extendedChecks=0,beatChecks=0,sectionChecks=0;const warnings=[];
for(const row of tables[0]){
 const meta=clean(row),rel=meta.filePath.replace(/^\//,''),audio=path.resolve(root,rel);assert(audio.startsWith(root+'/'));assert(fs.existsSync(audio),audio);if(fs.statSync(audio).size!==meta.fileSize)warnings.push({track_id:row.id,kind:'Audio byte size differs from exported database',file:audio,database_bytes:meta.fileSize,actual_bytes:fs.statSync(audio).size});audioPaths.add(audio);
 const track={id:row.id,metadata:meta,title:meta.title,artist:strings[2].get(row.artistId)?.name||'',album:strings[3].get(row.albumId)?.name||'',genre:strings[1].get(row.genreId)?.name||'',key:strings[5].get(row.keyId)?.name||'',bpm:row.tempo/100,audio_path:audio,analysis_files:[],cue_observations:[],beatgrids:[],cues:[]};
 const base=path.join(root,meta.analyzePath.replace(/^\//,'')).replace(/\.DAT$/i,'');
 for(const ext of ['DAT','EXT','2EX']){
  const p=base+'.'+ext;if(!fs.existsSync(p)){assert(ext!=='DAT','Required DAT analysis file is missing: '+p);warnings.push({track_id:row.id,kind:'Optional analysis file absent',file:p});continue;}const buf=fs.readFileSync(p),a=parseAnlz(buf);assert.equal(a.lenFile,buf.length);
  let offset=buf.readUInt32BE(4);const sectionList=[];
  for(const section of a.sections){const tag=buf.toString('ascii',offset,offset+4),len=buf.readUInt32BE(offset+8);assert.equal(len,section.lenTag);const end=offset+len;assert(end<=buf.length&&len>=12);sectionChecks++;
   const rec={tag,offset,length:len,header_length:buf.readUInt32BE(offset+4)};sectionList.push(rec);
   if(section.body?.cues){
    let cp=offset+rec.header_length;const count=tag==='PCO2'?buf.readUInt16BE(offset+16):buf.readUInt16BE(offset+18);assert.equal(count,section.body.cues.length);
    section.body.cues.forEach((c,i)=>{const raw=clean(c),extended=tag==='PCO2';assert.equal(buf.toString('ascii',cp,cp+4),extended?'PCP2':'PCPT');assert.equal(buf.readUInt32BE(cp+12),c.hotCue);assert.equal(buf.readUInt8(cp+(extended?16:28)),c.type);assert.equal(buf.readUInt32BE(cp+(extended?20:32)),c.time);assert.equal(buf.readUInt32BE(cp+(extended?24:36)),c.loopTime);if(extended)extendedChecks++;else basicChecks++;track.cue_observations.push({file:p,section:tag,section_offset:offset,entry_offset:cp,list_type:section.body.type,ordinal:i,raw});cp+=buf.readUInt32BE(cp+8);});assert.equal(cp,end);
   }
   if(tag==='PQTZ'){const beats=section.body.beats.map(cleanBeat=>clean(cleanBeat));assert.equal(buf.readUInt32BE(offset+20),beats.length);for(let i=0;i<beats.length;i++){const pos=offset+24+i*8;assert.equal(buf.readUInt16BE(pos),beats[i].beatNumber);assert.equal(buf.readUInt16BE(pos+2),beats[i].tempo);assert.equal(buf.readUInt32BE(pos+4),beats[i].time);beatChecks++;}track.beatgrids.push({file:p,section_offset:offset,beats});}
   if(tag==='PPTH'){const s=section.body.path.replace(/\0+$/,'');if(s!==meta.filePath)warnings.push({track_id:row.id,kind:'Analysis path differs from database path',pdb:meta.filePath,anlz:s});}
   offset=end;
  }
  assert.equal(offset,buf.length);track.analysis_files.push({file:p,sections:sectionList});
 }
 // Reconcile duplicated legacy and extended records using exact slot/type/timing.
 const groups=new Map();for(const o of track.cue_observations){const r=o.raw,key=JSON.stringify([r.hotCue,r.type,r.time,r.loopTime]);if(!groups.has(key))groups.set(key,[]);groups.get(key).push(o);}
 for(const obs of groups.values()){
  const extended=obs.filter(o=>o.section==='PCO2'),r=(extended[0]||obs[0]).raw,legacy=obs.find(o=>o.section==='PCOB')?.raw;
  const cue={kind:r.type===2?'loop':'cue',bank:r.hotCue?'hot':'memory',hot_cue_number:r.hotCue,hot_cue_label:r.hotCue?String.fromCharCode(64+r.hotCue):null,start_ms:r.time,end_ms:r.type===2?r.loopTime:null,comment_raw:r.comment??null,comment:(r.comment||'').replace(/\0+$/,''),color_id:r.colorId??null,color_code:r.colorCode??null,rgb:r.colorRed===undefined?null:[r.colorRed,r.colorGreen,r.colorBlue],loop_beats_numerator:r.loopNumerator??null,loop_beats_denominator:r.loopDenominator??null,legacy_status:legacy?.status??null,source_observations:obs.map(o=>({file:o.file,section:o.section,entry_offset:o.entry_offset}))};
  if(cue.kind==='loop')assert(cue.end_ms>cue.start_ms);
  if(new Set(extended.map(o=>JSON.stringify(o.raw))).size>1)warnings.push({track_id:row.id,kind:'Extended cue attributes differ',cue});
  track.cues.push(cue);
 }
 const slots=new Map();for(const c of track.cues.filter(c=>c.bank==='hot')){if(slots.has(c.hot_cue_number))warnings.push({track_id:row.id,kind:'Conflicting hot-cue slot records retained',slot:c.hot_cue_number});slots.set(c.hot_cue_number,c);}
 tracks.push(track);
}
const byId=new Map(tracks.map(t=>[t.id,t]));const playlists=tables[7].filter(p=>!p.rawIsFolder).map(p=>{
 const entries=tables[8].filter(e=>e.playlistId===p.id).sort((a,b)=>a.entryIndex-b.entryIndex);
 const indices=entries.map(e=>e.entryIndex);assert.deepEqual(indices,Array.from({length:entries.length},(_,i)=>i+1));
 for(const e of entries){const pos=e._io._byteOffset+e._parent.rowBase;assert.equal(pdbBytes.readUInt32LE(pos),e.entryIndex);assert.equal(pdbBytes.readUInt32LE(pos+4),e.trackId);assert.equal(pdbBytes.readUInt32LE(pos+8),e.playlistId);assert(byId.has(e.trackId));}
 return {id:p.id,name:p.name.body.text,parent_id:p.parentId,sort_order:p.sortOrder,entries:entries.map(e=>({position:e.entryIndex,track_id:e.trackId,title:byId.get(e.trackId).title,artist:byId.get(e.trackId).artist,audio_path:byId.get(e.trackId).audio_path}))};
});
const physicalAudio=before.filter(f=>/\.(mp3|m4a|wav|aiff?|flac)$/i.test(f.path));assert.equal(audioPaths.size,physicalAudio.length);assert(physicalAudio.every(f=>audioPaths.has(f.path)));
for(const f of before)assert.equal(sha(fs.readFileSync(f.path)),f.sha256,'Source changed: '+f.path);assert.deepEqual(walk(root),sourceFiles);
const cues=tracks.flatMap(t=>t.cues),summary={source_root:root,playlist_names:playlists.map(p=>p.name),playlist_entries:playlists.reduce((n,p)=>n+p.entries.length,0),database_tracks:tracks.length,audio_files:physicalAudio.length,analysis_files:tracks.reduce((n,t)=>n+t.analysis_files.length,0),unique_cue_and_loop_records:cues.length,hot_cues:cues.filter(c=>c.bank==='hot'&&c.kind==='cue').length,hot_loops:cues.filter(c=>c.bank==='hot'&&c.kind==='loop').length,memory_cues:cues.filter(c=>c.bank==='memory'&&c.kind==='cue').length,memory_loops:cues.filter(c=>c.bank==='memory'&&c.kind==='loop').length,tracks_with_cues:tracks.filter(t=>t.cues.length).length,beatgrid_records:tracks.reduce((n,t)=>n+t.beatgrids.reduce((a,b)=>a+b.beats.length,0),0),verification:{audio_references_resolve:true,audio_sizes_match_database:!warnings.some(w=>w.kind==='Audio byte size differs from exported database'),all_audio_accounted_for:true,playlist_indices_independently_checked:true,all_source_file_hashes_unchanged:true,source_files_hashed:before.length,original_metadata_bytes_copied_and_verified:true,analysis_section_boundaries_checked:sectionChecks,basic_cue_records_independently_checked:basicChecks,extended_cue_records_independently_checked:extendedChecks,beat_records_independently_checked:beatChecks},warnings,table_summary:tableSummary,limitations:['Extraction and preservation demonstrated; re-import into Rekordbox/CDJ has not been tested.','Original PIONEER metadata copied byte-for-byte, including exportExt.pdb and unknown analysis sections; opaque fields are preserved rather than claimed decoded.','Audio remains at its original absolute path and is hash-indexed, not duplicated in this extraction.','Stored playlist entry order is recovered; a different temporary UI sort order or actual performance order is not inferred.','No active library was changed and no source audio or metadata was written.'],parser:{package:'rekordbox-parser',version:require(parserRoot+'/package.json').version,source:'https://github.com/evanpurkhiser/rekordbox-parser'}};
write('extracted-playlist.json',{summary,playlists,tracks});write('verification.json',summary);write('source-manifest.json',before);
let text='REKORDBOX DEVICE EXPORT — EXTRACTION PROOF\n\n'+JSON.stringify(summary,null,2)+'\n\nPLAYLIST IN STORED ORDER\n';for(const p of playlists){text+='\n'+p.name+'\n';for(const e of p.entries){const t=byId.get(e.track_id);text+=`${String(e.position).padStart(2,'0')}. ${t.title}${t.artist?' — '+t.artist:''}\n    BPM ${t.bpm} | Key ${t.key} | ${t.cues.length} cue/loop records | Track ID ${t.id}\n    ${t.audio_path}\n`;for(const c of t.cues)text+=`    ${c.bank} ${c.hot_cue_label||''} ${c.kind}: ${c.start_ms} ms${c.end_ms!==null?' → '+c.end_ms+' ms':''}${c.comment?' | '+c.comment:''}${c.rgb?' | RGB '+c.rgb.join(','):''}\n`;}}
fs.writeFileSync(path.join(out,'playlist-and-cues.txt'),text);fs.writeFileSync(path.join(out,'playlist.m3u8'),'#EXTM3U\n'+playlists.flatMap(p=>p.entries.map(e=>'#EXTINF:-1,'+e.title+'\n'+e.audio_path)).join('\n')+'\n');
console.log(JSON.stringify(summary,null,2));
