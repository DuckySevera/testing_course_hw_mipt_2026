import http from 'k6/http';
import { check, group } from 'k6';

const BASE_URL = __ENV.BASE_URL || 'http://localhost:3333';
const SCALE = Number(__ENV.SCALE || '1');

// 5-step ladder: 80 -> 140 -> 200 -> 260 -> 340 total RPS (25s per step: 2s ramp + 23s hold).
// Read/Write split: 70% read (40% GET /api/quotes, 30% GET /api/ratings) /
// 30% write (15% POST /api/pizza + 15% POST /api/ratings via 15% write-flow iterations).
const STEP_TOTAL_RPS = [80, 140, 200, 260, 340].map((rps) => Math.round(rps * SCALE));

function buildStages(share) {
  const stages = [];
  STEP_TOTAL_RPS.forEach((totalRps, idx) => {
    const target = Math.max(1, Math.round(totalRps * share));
    if (idx === 0) {
      stages.push({ duration: '25s', target });
    } else {
      stages.push({ duration: '2s', target });
      stages.push({ duration: '23s', target });
    }
  });
  return stages;
}

export const options = {
  summaryTrendStats: ['avg', 'min', 'med', 'max', 'p(90)', 'p(95)', 'p(99)'],
  scenarios: {
    read_quotes: {
      executor: 'ramping-arrival-rate',
      exec: 'readQuotes',
      startRate: Math.max(1, Math.round(STEP_TOTAL_RPS[0] * 0.4)),
      timeUnit: '1s',
      preAllocatedVUs: 80,
      maxVUs: 400,
      stages: buildStages(0.4),
    },
    read_ratings: {
      executor: 'ramping-arrival-rate',
      exec: 'readRatings',
      startRate: Math.max(1, Math.round(STEP_TOTAL_RPS[0] * 0.3)),
      timeUnit: '1s',
      preAllocatedVUs: 80,
      maxVUs: 400,
      stages: buildStages(0.3),
    },
    write_pizza_and_rating: {
      executor: 'ramping-arrival-rate',
      exec: 'writePizzaAndRating',
      startRate: Math.max(1, Math.round(STEP_TOTAL_RPS[0] * 0.15)),
      timeUnit: '1s',
      preAllocatedVUs: 80,
      maxVUs: 400,
      stages: buildStages(0.15),
    },
  },
  thresholds: {
    http_req_duration: ['p(95)<150', 'p(99)<300'],
    http_req_failed: ['rate<0.01'],
    checks: ['rate>0.99'],
  },
};

function randomInt(min, max) {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

function safeJson(res) {
  try {
    return res.json();
  } catch (_) {
    return null;
  }
}

export function setup() {
  const username = `loaduser_${Date.now()}_${randomInt(1000, 9999)}`;
  const password = 'loadtest_password_123';
  const headers = { 'Content-Type': 'application/json' };

  const regRes = http.post(
    `${BASE_URL}/api/users`,
    JSON.stringify({ username, password }),
    { headers, tags: { endpoint: 'POST /api/users' } }
  );
  if (regRes.status !== 201 && regRes.status !== 400) {
    throw new Error(`User registration failed: status=${regRes.status} body=${regRes.body}`);
  }

  const loginRes = http.post(
    `${BASE_URL}/api/users/token/login`,
    JSON.stringify({ username, password }),
    { headers, tags: { endpoint: 'POST /api/users/token/login' } }
  );
  const token = safeJson(loginRes)?.token;
  if (loginRes.status !== 200 || !token) {
    throw new Error(`User login failed: status=${loginRes.status} body=${loginRes.body}`);
  }

  return { token };
}

export function readQuotes() {
  group('GET /api/quotes', () => {
    const res = http.get(`${BASE_URL}/api/quotes`, {
      tags: { endpoint: 'GET /api/quotes' },
    });
    const body = safeJson(res);
    check(res, {
      'quotes: status 200': (r) => r.status === 200,
      'quotes: non-empty quotes array': () => Array.isArray(body?.quotes) && body.quotes.length > 0,
    });
  });
}

export function readRatings(data) {
  group('GET /api/ratings', () => {
    const res = http.get(`${BASE_URL}/api/ratings`, {
      headers: { Authorization: `Token ${data.token}` },
      tags: { endpoint: 'GET /api/ratings' },
    });
    const body = safeJson(res);
    check(res, {
      'get ratings: status 200': (r) => r.status === 200,
      'get ratings: ratings array present': () => Array.isArray(body?.ratings),
    });
  });
}

export function writePizzaAndRating(data) {
  const authHeaders = {
    'Content-Type': 'application/json',
    Authorization: `Token ${data.token}`,
  };

  let pizzaId = null;

  group('POST /api/pizza', () => {
    const maxToppings = randomInt(2, 6);
    const minToppings = randomInt(1, Math.min(2, maxToppings));
    const payload = {
      maxCaloriesPerSlice: randomInt(8, 24) * 50, // 400..1200
      mustBeVegetarian: Math.random() < 0.5,
      minNumberOfToppings: minToppings,
      maxNumberOfToppings: maxToppings,
    };

    const res = http.post(`${BASE_URL}/api/pizza`, JSON.stringify(payload), {
      headers: authHeaders,
      tags: { endpoint: 'POST /api/pizza' },
    });
    const body = safeJson(res);
    pizzaId = body?.pizza?.id ?? null;

    check(res, {
      'pizza: status 200': (r) => r.status === 200,
      'pizza: valid pizza.id returned': () => typeof pizzaId === 'number' && pizzaId > 0,
    });
  });

  if (pizzaId !== null) {
    group('POST /api/ratings', () => {
      const stars = randomInt(1, 5);
      const res = http.post(
        `${BASE_URL}/api/ratings`,
        JSON.stringify({ pizza_id: pizzaId, stars }),
        {
          headers: authHeaders,
          tags: { endpoint: 'POST /api/ratings' },
        }
      );
      const body = safeJson(res);
      check(res, {
        'post rating: status 201': (r) => r.status === 201,
        'post rating: valid rating body': () => body?.pizza_id === pizzaId && body?.stars === stars,
      });
    });
  }
}
