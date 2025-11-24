/**
 * Audio Validation Utilities
 * Browser compatibility and device detection for audio capture
 */

interface BrowserSupportResult {
  supported: boolean;
  message: string;
}

interface AudioDeviceCheck {
  hasMicrophone: boolean;
  hasAudioOutput: boolean;
}

interface AudioStreamConfig {
  sampleRate: number;
  channelCount: number;
  echoCancellation: boolean;
  noiseSuppression: boolean;
  autoGainControl: boolean;
}

/**
 * Validates browser support for dual-source audio capture
 * System audio capture via getDisplayMedia only works on Chrome/Edge/Opera
 */
export function validateBrowserSupport(): BrowserSupportResult {
  // Check if mediaDevices API exists
  if (!navigator.mediaDevices) {
    return {
      supported: false,
      message:
        'Media Devices API not supported. Please use a modern browser.',
    };
  }

  // Check if getDisplayMedia exists (required for system audio)
  if (!navigator.mediaDevices.getDisplayMedia) {
    return {
      supported: false,
      message:
        'Screen capture (display media) not supported. Cannot capture system audio.',
    };
  }

  // Detect browser from user agent
  const ua = navigator.userAgent.toLowerCase();
  const isChrome = ua.includes('chrome') && !ua.includes('edg');
  const isEdge = ua.includes('edg');
  const isOpera = ua.includes('opr') || ua.includes('opera');
  const isFirefox = ua.includes('firefox');

  if (isFirefox) {
    return {
      supported: false,
      message:
        'Firefox does not support system audio capture on Windows. Please use Chrome, Edge, or Opera for full functionality.',
    };
  }

  if (isChrome || isEdge || isOpera) {
    return {
      supported: true,
      message: 'Browser fully supported for audio capture.',
    };
  }

  // Unknown browser - might work, provide warning
  return {
    supported: true,
    message:
      'Unknown browser. System audio capture may not work. Chrome or Edge recommended.',
  };
}

/**
 * Checks for available audio input/output devices
 */
export async function checkAudioDevices(): Promise<AudioDeviceCheck> {
  try {
    if (!navigator.mediaDevices?.enumerateDevices) {
      return {
        hasMicrophone: false,
        hasAudioOutput: false,
      };
    }

    const devices = await navigator.mediaDevices.enumerateDevices();

    const hasMicrophone = devices.some(
      (device) => device.kind === 'audioinput'
    );
    const hasAudioOutput = devices.some(
      (device) => device.kind === 'audiooutput'
    );

    return {
      hasMicrophone,
      hasAudioOutput,
    };
  } catch (err) {
    console.error('Failed to enumerate audio devices:', err);
    return {
      hasMicrophone: false,
      hasAudioOutput: false,
    };
  }
}

/**
 * Returns recommended audio configuration for Whisper transcription
 */
export function getRecommendedConfig(): AudioStreamConfig {
  return {
    sampleRate: 16000, // Whisper expects 16kHz
    channelCount: 1, // Mono audio
    echoCancellation: true,
    noiseSuppression: true,
    autoGainControl: true,
  };
}
