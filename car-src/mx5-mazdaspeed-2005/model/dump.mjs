// app parts as json for joins_app.py
import {writeFileSync} from 'fs';const p=(await import(process.argv[2]+'/data/parts.js')).default;writeFileSync(process.argv[3],JSON.stringify(p));
