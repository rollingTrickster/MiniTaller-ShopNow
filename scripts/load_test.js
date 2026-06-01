// k6 load test — Etapa 1 Diagnóstico
// Uso: k6 run scripts/load_test.js
import http from 'k6/http';
import { sleep, check } from 'k6';

export const options = {
  vus: 100,        // 100 usuarios concurrentes
  iterations: 1000, // 1000 requests en total
};

export default function () {
  const res = http.get('http://localhost:8000/api/products?popular=true');

  check(res, {
    'status 200': (r) => r.status === 200,
    'X-Cache header presente': (r) => r.headers['X-Cache'] !== undefined,
  });
}
