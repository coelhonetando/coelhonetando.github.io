import {test} from 'node:test';
import assert from 'node:assert/strict';
import {nearby, validPoint, safeLink, plain} from './dados.mjs';
const origin={latitude:-4.25,longitude:-43.01};
test('postes sem coordenadas não viram pinos',()=>assert.equal(validPoint({latitude:null,longitude:null}), false));
test('busca por rua funciona com e sem acentos',()=>assert.equal(plain('Avenida dos Apóstolos'),'avenida dos apostolos'));
test('não inventa um poste se não há posição próxima',()=>assert.equal(nearby(origin,[{latitude:-4.26,longitude:-43.01}],16).kind,'none'));
test('acha o mais próximo no cadastro',()=>assert.equal(nearby(origin,[origin,{latitude:-4.26,longitude:-43.01}],8).kind,'nearest'));
test('trata empate de GPS sem afirmar número exato',()=>assert.equal(nearby(origin,[origin,{latitude:-4.25008,longitude:-43.01}],10).kind,'multiple'));
test('recusa precisão baixa',()=>assert.equal(nearby(origin,[origin],110).kind,'imprecise'));
test('só permite links https do destino aprovado',()=>{
 assert.equal(safeLink('https://drive.google.com@bad.example/file',['drive.google.com']),null);
 assert.equal(safeLink('javascript:alert(1)',['drive.google.com']),null);
 assert.equal(safeLink('https://drive.google.com/file/1',['drive.google.com']).hostname,'drive.google.com');
});
