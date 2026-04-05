"use client";

export function ConsentToggle({ enabled, onToggle }: { enabled: boolean; onToggle: () => void }) {
  return <button className={`switch ${enabled ? "on" : ""}`} onClick={onToggle} aria-label="Toggle telemetry consent" />;
}
