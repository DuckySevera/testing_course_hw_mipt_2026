import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = __ENV.BASE_URL || 'http://localhost:3333';

export default function () {
  const res = http.get(`${BASE_URL}/api/quotes`);

  check(res, {
    'status is 200': (r) => r.status === 200,
    'quotes is a non-empty array': (r) => {
      const body = r.json();
      return Array.isArray(body?.quotes) && body.quotes.length > 0;
    },
  });

  sleep(0.5);
}
