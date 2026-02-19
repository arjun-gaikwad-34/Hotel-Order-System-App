/**
 * @deprecated — This legacy API module is no longer in use.
 *
 * All API calls now go through: frontend/src/services/api.js
 * which provides:
 *   • Centralized Axios client with interceptors
 *   • Auth token injection
 *   • Normalized error handling
 *   • Proper /api/v1 base URL
 *
 * This file is retained temporarily for reference during migration.
 * It will be removed in a future cleanup PR.
 */

throw new Error(
  'Legacy api.js imported — use "src/services/api" instead. ' +
    'See frontend/src/services/api.js for the replacement.',
);
