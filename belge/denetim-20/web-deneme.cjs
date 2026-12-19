// node web-deneme.cjs /yol/emreanduv-tamga-yolu/ortak
process.chdir(process.argv[2]);
const fs=require('fs'),vm=require('vm'),assert=require('assert');
for (let p of ['web','MRANDUVOS','__STEAM','Electron','OculusBrowser','Quest','ios','android']){
 let mobile=['ios','android'].includes(p),db={},w={navigator:{userAgent:p},localStorage:{getItem:k=>db[k],setItem:(k,v)=>db[k]=v},Capacitor:{getPlatform:()=>mobile?p:'web',Plugins:{NativePurchases:{}}}};
 if(['MRANDUVOS','__STEAM'].includes(p))w[p]=1;
 w.window=w;for(let n of ['web-kilit','tam-surum'])vm.runInNewContext(fs.readFileSync(n+'.js','utf8'),w)
 let a=w.TamSurum;assert.equal(w.WebKilit.var(),p=='web');assert.equal(a.webKilidi(),p=='web');assert.equal(a.kilitVar(),mobile);
 for(let i=1;i<=24;i++)assert.equal(a.kilitVar(i,1),i>23&&(mobile||p=='web'))
 db={};assert(!a.kilitVar(46,25));assert.equal(a.kilitVar(47,47),mobile||p=='web');console.log(p,'OK')
}
