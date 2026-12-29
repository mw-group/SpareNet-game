const moduleName=process.env.CANVAS_MODULE || '@napi-rs/canvas';
try { module.exports=require(moduleName); }
catch { module.exports=require(process.env.HOME+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@napi-rs/canvas'); }
