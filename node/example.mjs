import { SmmRedClient } from './smmRedClient.mjs';

const apiKey = process.env.SMM_RED_API_KEY;
if (!apiKey) {
  console.error('Set SMM_RED_API_KEY in your environment first.');
  process.exit(1);
}

const client = new SmmRedClient(apiKey);

const balance = await client.balance();
console.log(`Balance: ${balance.balance} ${balance.currency}`);

const services = await client.services();
console.log(`Active services: ${services.length}`);

const sampleIds = services.slice(0, 3).map((s) => s.service);
const stats = await client.stats(sampleIds);
console.log('Sample live stats:', JSON.stringify(stats, null, 2));
