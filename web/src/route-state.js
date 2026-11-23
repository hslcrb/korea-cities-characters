// SPDX-License-Identifier: MIT
// Only these bundled routes may reach the asset loader.
const routes = Object.freeze({
    suwon: Object.freeze({city:'suwon', asset:'suwon', expressions:false}),
    'suwon-expressions': Object.freeze({city:'suwon', asset:'suwon-expressions', expressions:true}),
    goyang: Object.freeze({city:'goyang', asset:'goyang', expressions:false}),
});
export function resolveRoute(hash) {
    const slug = typeof hash === 'string' && hash.startsWith('#') ? hash.slice(1) : '';
    return Object.hasOwn(routes,slug) ? routes[slug] : null;
}
