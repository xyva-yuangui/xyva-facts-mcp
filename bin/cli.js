#!/usr/bin/env node
const {spawn}=require('child_process');const path=require('path');
const p=spawn('python3',[path.join(__dirname,'..','xyva_mcp_server.py')],{stdio:'inherit'});
p.on('exit',c=>process.exit(c??0));
