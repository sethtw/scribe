/**
 * BrowserWarning Component - Displays browser compatibility warnings
 */

import { useState } from 'react';
import { validateBrowserSupport } from '../utils/audioValidation';

const DISMISSAL_KEY = 'browser-warning-dismissed';

export function BrowserWarning() {
  // Initialize browser check immediately
  const [browserCheck] = useState(() => validateBrowserSupport());
  const [isDismissed, setIsDismissed] = useState(
    () => localStorage.getItem(DISMISSAL_KEY) === 'true'
  );

  const handleDismiss = () => {
    setIsDismissed(true);
    localStorage.setItem(DISMISSAL_KEY, 'true');
  };

  // Determine if we should show the warning
  const isUnknownBrowser = browserCheck.supported && browserCheck.message.toLowerCase().includes('unknown');
  const isError = !browserCheck.supported;
  const isWarning = isUnknownBrowser;

  // Don't show anything for fully supported browsers
  const shouldShow = isError || (isWarning && !isDismissed);

  if (!shouldShow) {
    return null;
  }

  return (
    <div
      className={`browser-warning ${isError ? 'error' : 'warning'}`}
      data-testid="browser-warning"
      role="alert"
    >
      <div className="warning-content">
        <span className="warning-icon">{isError ? '⚠️' : 'ℹ️'}</span>
        <span className="warning-message">{browserCheck.message}</span>
      </div>

      {/* Only show dismiss button for warnings, not critical errors */}
      {isWarning && !isError && (
        <button
          className="dismiss-button"
          onClick={handleDismiss}
          aria-label="Dismiss warning"
        >
          ✕
        </button>
      )}
    </div>
  );
}
