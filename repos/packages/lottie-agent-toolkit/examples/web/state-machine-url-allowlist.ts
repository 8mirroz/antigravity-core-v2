const ALLOWED_PROTOCOLS = new Set(['https:']);
const ALLOWED_HOSTS = new Set<string>([]);

export function openAllowedStateMachineUrl(value: string): void {
  if (!navigator.userActivation.isActive) {
    throw new Error('State-machine URL actions require a user gesture.');
  }

  const url = new URL(value);
  if (!ALLOWED_PROTOCOLS.has(url.protocol) || !ALLOWED_HOSTS.has(url.hostname)) {
    throw new Error(`Blocked state-machine URL: ${url.href}`);
  }

  window.open(url.href, '_blank', 'noopener,noreferrer');
}
