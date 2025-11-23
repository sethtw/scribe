/**
 * AudioLevelMeter - Visual VU meter for audio levels
 * Displays audio level with color-coded states (normal, warning, danger)
 */

import './AudioLevelMeter.css';

interface AudioLevelMeterProps {
  label: string;
  level: number; // 0-1 range
  className?: string;
  showLabel?: boolean;
}

export function AudioLevelMeter({
  label,
  level,
  className = '',
  showLabel = true,
}: AudioLevelMeterProps) {
  // Clamp level to 0-1 range
  const clampedLevel = Math.max(0, Math.min(1, level));
  const percentage = Math.round(clampedLevel * 100);

  // Determine color state based on level
  const getColorState = (): string => {
    if (clampedLevel > 0.95) return 'danger';
    if (clampedLevel > 0.8) return 'warning';
    return 'normal';
  };

  const colorState = getColorState();

  return (
    <div className={`audio-level-meter ${className}`}>
      {showLabel && <label className="meter-label">{label}</label>}

      <div className="meter-container">
        <div
          role="meter"
          aria-label={`${label} audio level: ${percentage}%`}
          aria-valuenow={percentage}
          aria-valuemin={0}
          aria-valuemax={100}
          className={`meter-bar meter-${colorState}`}
        >
          <div
            className="meter-fill"
            style={{ width: `${percentage}%` }}
          />
        </div>

        <span className="meter-value">{percentage}%</span>
      </div>
    </div>
  );
}
