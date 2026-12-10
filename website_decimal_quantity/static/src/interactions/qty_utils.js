import { localization } from '@web/core/l10n/localization';

/** Separador decimal del idioma activo (',' en español). */
export function decimalPoint() {
    return localization.decimalPoint || ',';
}

/** Admite "5,5" y "5.5": devuelve un float (NaN si no es número). */
export function parseQty(value) {
    return parseFloat(String(value ?? '').trim().replace(',', '.'));
}

/** Formatea la cantidad con el separador decimal del idioma ("5,5"). */
export function formatQty(value) {
    return String(value).replace('.', decimalPoint());
}
