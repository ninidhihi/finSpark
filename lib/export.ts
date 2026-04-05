export const downloadFunnelPng = (steps: { step: string; value: number; dropOff: number }[]) => {
  const height = Math.max(320, steps.length * 78);
  const width = 920;
  const blockHeight = 52;

  const svg = `
  <svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}">
    <rect width="100%" height="100%" fill="#0f1020" rx="24" />
    <text x="48" y="58" fill="#ffffff" font-family="Arial, sans-serif" font-size="28" font-weight="700">FeaturePulse Funnel Export</text>
    ${steps
      .map((item, index) => {
        const top = 90 + index * 72;
        const blockWidth = 640 - index * 58;
        const left = (width - blockWidth) / 2;
        return `
          <rect x="${left}" y="${top}" width="${blockWidth}" height="${blockHeight}" rx="18" fill="#7F77DD" opacity="${1 - index * 0.08}" />
          <text x="${width / 2}" y="${top + 21}" text-anchor="middle" fill="#ffffff" font-family="Arial, sans-serif" font-size="17" font-weight="700">${item.step}</text>
          <text x="${width / 2}" y="${top + 40}" text-anchor="middle" fill="#dfe3ff" font-family="Arial, sans-serif" font-size="14">${item.value} users${item.dropOff ? ` • ${item.dropOff}% drop-off` : ""}</text>
        `;
      })
      .join("")}
  </svg>`;

  const blob = new Blob([svg], { type: "image/svg+xml;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "featurepulse-funnel.png";
  link.click();
  URL.revokeObjectURL(url);
};
