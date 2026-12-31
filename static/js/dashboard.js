(() => {
  const canvas = document.getElementById("trend-chart");
  const points = window.pennywiseTrend || [];
  if (!canvas || !points.length) return;

  const draw = () => {
    const rect = canvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    const ratio = window.devicePixelRatio || 1;
    canvas.width = rect.width * ratio;
    canvas.height = rect.height * ratio;
    const ctx = canvas.getContext("2d");
    ctx.scale(ratio, ratio);

    const width = rect.width;
    const height = rect.height;
    const pad = { top: 12, right: 12, bottom: 32, left: 48 };
    const plotWidth = width - pad.left - pad.right;
    const plotHeight = height - pad.top - pad.bottom;
    const maxValue = Math.max(1, ...points.flatMap((point) => [point.income, point.expenses]));
    const scaleMax = Math.ceil(maxValue / 5000) * 5000 || 5000;
    const formatTick = (value) => value >= 1000 ? `₹${Math.round(value / 1000)}k` : `₹${value}`;

    ctx.clearRect(0, 0, width, height);
    ctx.font = "11px DM Sans, sans-serif";
    ctx.textBaseline = "middle";
    ctx.textAlign = "right";
    for (let tick = 0; tick <= 4; tick += 1) {
      const y = pad.top + plotHeight * tick / 4;
      const value = scaleMax * (4 - tick) / 4;
      ctx.strokeStyle = "#eef0f3";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(pad.left, y);
      ctx.lineTo(width - pad.right, y);
      ctx.stroke();
      ctx.fillStyle = "#9ba2ad";
      ctx.fillText(formatTick(value), pad.left - 8, y);
    }

    const series = [
      { key: "income", color: "#6f70d8" },
      { key: "expenses", color: "#53b9a1" },
    ];
    const group = plotWidth / points.length;
    const barWidth = Math.min(19, group * 0.28);
    series.forEach((item, seriesIndex) => {
      points.forEach((point, index) => {
        const value = Number(point[item.key]) || 0;
        const barHeight = value / scaleMax * plotHeight;
        const x = pad.left + index * group + group / 2 + (seriesIndex ? 2 : -barWidth - 2);
        const y = pad.top + plotHeight - barHeight;
        ctx.fillStyle = item.color;
        ctx.beginPath();
        ctx.roundRect(x, y, barWidth, Math.max(barHeight, 2), 4);
        ctx.fill();
      });
    });

    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    points.forEach((point, index) => {
      ctx.fillStyle = "#9ba2ad";
      ctx.fillText(point.month, pad.left + index * group + group / 2, height - pad.bottom + 12);
    });
  };
  draw();
  window.addEventListener("resize", draw);
})();
