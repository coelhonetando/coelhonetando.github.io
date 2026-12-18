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

import {streetQuery,queryFor,googleLink,googleEmbed,streetsFrom,coordsKml,catalogCsv} from './dados.mjs';
test('ficha sem posição agrupa a rua, sem promover coordenadas',()=>{
  const rows=[{rua:'Avenida dos Apóstolos',bairro:'Loteamento Bonsucesso',codigo:'BS03AA',numero:'03',latitude:null,longitude:null}];
  const [s]=streetsFrom(rows);
  assert.equal(s.postes.length,1);
  assert.equal(queryFor(s),streetQuery(rows[0]));
  assert.equal(googleLink(queryFor(s)).searchParams.get('query'),streetQuery(s));
  assert.equal(googleEmbed(queryFor(s),17).hostname,'www.google.com');
  assert.ok(!coordsKml([s],rows).includes('<Placemark>'));
  assert.ok(catalogCsv([s],rows).includes('"Não confirmada"'));
});
test('pino de rua e pino do poste ficam separados no KML',()=>{
  const p={rua:'Via A & B',bairro:'Bairro',codigo:'AA01',numero:'01',latitude:-4.1,longitude:-43.2};
  const [s]=streetsFrom([p],[{...p,latitude:-4.2,longitude:-43.1}]);
  const kml=coordsKml([s],[p]);
  assert.ok(kml.includes('Via A &amp; B'));
  assert.ok(kml.includes('<coordinates>-43.2,-4.1,0</coordinates>'));
  assert.ok(kml.includes('<coordinates>-43.1,-4.2,0</coordinates>'));
  assert.equal(googleLink(queryFor(p)).searchParams.get('query'),'-4.1,-43.2');
  assert.ok(catalogCsv([s],[p]).includes(',-4.1,-43.2,'));
});
