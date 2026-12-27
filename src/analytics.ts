/**
 * GoatCounter (https://www.goatcounter.com) — privacy-friendly visit counts:
 * no cookies, no personal data, no cross-site tracking. Suited to a K-12 site.
 *
 * The site code below must exist as a GoatCounter account
 * (dashboard: https://catobigato.goatcounter.com). Set it to '' to turn
 * counting off entirely.
 */
export const GOATCOUNTER_CODE = 'catobigato';
export const GOATCOUNTER_ENDPOINT = GOATCOUNTER_CODE ? `https://${GOATCOUNTER_CODE}.goatcounter.com/count` : '';
