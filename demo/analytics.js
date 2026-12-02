'use strict';
// Pure reporting helpers shared by the browser and the Node regression suite.
(function (root) {
    const sum = (rows, key) => rows.reduce((acc, row) => acc + Number(row[key]), 0);
    const cents = n => Math.round(Number(n) * 100);
    const ratio = (a, b) => b > 0 ? a / b : null;
    function calendarDays(rows) {
        if (!rows.length) return [];
        const byDay = new Map(rows.map(r => [r.order_date, r]));
        const start = Date.parse(rows[0].order_date + 'T00:00:00Z');
        const end = Date.parse(rows.at(-1).order_date + 'T00:00:00Z');
        if (!Number.isFinite(start) || !Number.isFinite(end) || end < start || end - start > 3660 * 86400000) throw Error('Invalid reporting period');
        const result = [];
        for (let t = start; t <= end; t += 86400000) {
            const order_date = new Date(t).toISOString().slice(0, 10);
            result.push(byDay.get(order_date) || {order_date, net_revenue: 0, paid_orders: 0, all_orders: 0, cancelled_orders: 0, refunded_orders: 0});
        }
        return result;
    }
    function channelMetrics(rows) {
        const total = sum(rows, 'net_revenue');
        return rows.map(r => ({...r, revenue_per_session: ratio(r.net_revenue, r.sessions), revenue_share: ratio(r.net_revenue, total)}));
    }
    function checks(d) {
        const b = d.metadata.baseline;
        const revenue = cents(b.revenue);
        const integer = n => Number.isSafeInteger(n) && n >= 0;
        const money = n => typeof n === 'number' && Number.isFinite(n);
        const validRows = d.daily.length > 0 && d.channels.length > 0 && d.categories.length > 0 && d.repeat.length === 1;
        if (!validRows) return [{label:'Reporting tables present', pass:false}];
        const r = d.repeat[0];
        const results = [
            {label:'Four revenue marts reconcile to source', pass:[sum(d.daily,'net_revenue'),sum(d.channels,'net_revenue'),sum(d.categories,'net_revenue'),r.total_customer_revenue].every(v => money(v) && cents(v) === revenue)},
            {label:'Paid and total order counts match source', pass:sum(d.daily,'paid_orders') === b.paid_orders && sum(d.daily,'all_orders') === b.orders},
            {label:'Daily order statuses balance', pass:d.daily.every(x => [x.all_orders,x.paid_orders,x.cancelled_orders,x.refunded_orders].every(integer) && x.all_orders === x.paid_orders+x.cancelled_orders+x.refunded_orders && money(x.net_revenue) && x.net_revenue >= 0)},
            {label:'Session counts match source', pass:sum(d.channels,'sessions') === b.sessions && sum(d.channels,'converted_sessions') === b.converted_sessions},
            {label:'Channel conversions are valid', pass:d.channels.every(x => integer(x.sessions) && integer(x.converted_sessions) && x.converted_sessions <= x.sessions && (x.sessions > 0 ? money(x.conversion_rate) && Math.abs(x.conversion_rate-x.converted_sessions/x.sessions) <= .000051 : x.conversion_rate === null))},
            {label:'Customer counts and repeat rate match source', pass:r.paying_customers === b.paying_customers && r.repeat_customers === b.repeat_customers && integer(r.paying_customers) && integer(r.repeat_customers) && r.repeat_customers <= r.paying_customers && (r.paying_customers > 0 ? money(r.repeat_customer_rate) && Math.abs(r.repeat_customer_rate-r.repeat_customers/r.paying_customers) <= .000051 : r.repeat_customer_rate === null)},
            {label:'Reporting dimensions have unique keys', pass:[[d.daily,'order_date'],[d.channels,'channel'],[d.categories,'category']].every(([rows,k]) => new Set(rows.map(x=>x[k])).size === rows.length)}
        ];
        if (d.marketing) {
            const m = d.marketing;
            results.push({label:'All attribution models reconcile to paid revenue',pass:m.total_revenue_cents === revenue && ['first_touch_cents','conversion_session_cents','linear_cents'].every(k=>m.channels.every(r=>integer(r[k]))&&sum(m.channels,k)===revenue)});
            results.push({label:'Marketing session and order totals match source',pass:sum(m.channels,'sessions')===b.sessions&&sum(m.channels,'conversion_orders')===b.paid_orders});
        }
        return results;
    }
    const api = {sum, ratio, calendarDays, channelMetrics, checks};
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
    else root.CommerceAnalytics = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
