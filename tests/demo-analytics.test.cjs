const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {calendarDays, channelMetrics, checks} = require('../demo/analytics.js');
test('calendar fills missing dates across month boundaries without changing totals', () => {
    const rows = calendarDays([{order_date:'2026-01-31',net_revenue:12},{order_date:'2026-02-02',net_revenue:8}]);
    assert.deepEqual(rows.map(x=>x.net_revenue),[12,0,8]);
    assert.equal(rows[1].order_date,'2026-02-01');
});
test('channel ratios use all channels and guard zero denominators', () => {
    const rows = channelMetrics([{net_revenue:30,sessions:3},{net_revenue:10,sessions:0}]);
    assert.equal(rows[0].revenue_per_session,10);
    assert.equal(rows[0].revenue_share,.75);
    assert.equal(rows[1].revenue_per_session,null);
});
const fixture = () => ({
    metadata:{baseline:{revenue:'100.00',orders:3,paid_orders:2,sessions:5,converted_sessions:2,paying_customers:1,repeat_customers:1}},
    daily:[{order_date:'2026-01-01',net_revenue:100,all_orders:3,paid_orders:2,cancelled_orders:1,refunded_orders:0}],
    channels:[{channel:'organic',net_revenue:100,sessions:5,converted_sessions:2,conversion_rate:.4}],
    categories:[{category:'Home',net_revenue:100}],
    repeat:[{paying_customers:1,repeat_customers:1,repeat_customer_rate:1,total_customer_revenue:100}]
});
test('valid reconciliation passes; tampering fails', () => {
    const d = fixture();
    assert.ok(checks(d).every(c=>c.pass));
    d.channels[0].net_revenue = 99;
    assert.equal(checks(d)[0].pass,false);
    d.channels[0].converted_sessions = 8;
    assert.ok(checks(d).filter(c=>!c.pass).length >= 3);
});
test('exported pipeline snapshot passes the same browser checks', {skip:!fs.existsSync('demo/data.json')}, () => {
    const d = JSON.parse(fs.readFileSync('demo/data.json','utf8'));
    assert.deepEqual(checks(d).filter(c=>!c.pass),[]);
});
