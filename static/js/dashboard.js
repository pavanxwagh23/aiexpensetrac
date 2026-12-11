document.addEventListener("DOMContentLoaded", function () {
    const trendsCtx = document.getElementById("monthlyTrendsChart");
    const categoryCtx = document.getElementById("categoryPieChart");

    if (!trendsCtx && !categoryCtx) return;

    fetch("/api/dashboard/chart-data")
        .then((response) => response.json())
        .then((data) => {
            // 1. Monthly Trends Chart (Income vs Expenses)
            if (trendsCtx && data.trends) {
                new Chart(trendsCtx, {
                    type: "bar",
                    data: {
                        labels: data.trends.labels,
                        datasets: [
                            {
                                label: "Income (₹)",
                                data: data.trends.income,
                                backgroundColor: "rgba(16, 185, 129, 0.8)",
                                borderColor: "#10b981",
                                borderWidth: 1,
                                borderRadius: 6,
                            },
                            {
                                label: "Expenses (₹)",
                                data: data.trends.expenses,
                                backgroundColor: "rgba(239, 68, 68, 0.8)",
                                borderColor: "#ef4444",
                                borderWidth: 1,
                                borderRadius: 6,
                            },
                        ],
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        interaction: {
                            mode: "index",
                            intersect: false,
                        },
                        plugins: {
                            legend: {
                                position: "top",
                                labels: {
                                    boxWidth: 14,
                                    font: { size: 12, weight: 600 },
                                },
                            },
                            tooltip: {
                                callbacks: {
                                    label: function (context) {
                                        let label = context.dataset.label || "";
                                        let val = context.parsed.y || 0;
                                        return `${label}: ₹${val.toLocaleString("en-IN", { minimumFractionDigits: 2 })}`;
                                    },
                                },
                            },
                        },
                        scales: {
                            x: {
                                grid: { display: false },
                            },
                            y: {
                                beginAtZero: true,
                                ticks: {
                                    callback: function (val) {
                                        return "₹" + val.toLocaleString("en-IN");
                                    },
                                },
                            },
                        },
                    },
                });
            }

            // 2. Category Breakdown Chart (Doughnut)
            if (categoryCtx && data.categories && data.categories.labels.length > 0) {
                const palette = [
                    "#6366f1", // Indigo
                    "#06b6d4", // Cyan
                    "#f59e0b", // Amber
                    "#10b981", // Emerald
                    "#ec4899", // Pink
                    "#8b5cf6", // Purple
                    "#3b82f6", // Blue
                    "#ef4444", // Red
                    "#14b8a6", // Teal
                    "#84cc16", // Lime
                    "#64748b", // Slate
                ];

                new Chart(categoryCtx, {
                    type: "doughnut",
                    data: {
                        labels: data.categories.labels,
                        datasets: [
                            {
                                data: data.categories.data,
                                backgroundColor: palette.slice(0, data.categories.labels.length),
                                borderWidth: 2,
                                borderColor: "#ffffff",
                            },
                        ],
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                position: "bottom",
                                labels: {
                                    boxWidth: 12,
                                    padding: 12,
                                    font: { size: 11 },
                                },
                            },
                            tooltip: {
                                callbacks: {
                                    label: function (context) {
                                        let label = context.label || "";
                                        let val = context.parsed || 0;
                                        return ` ${label}: ₹${val.toLocaleString("en-IN", { minimumFractionDigits: 2 })}`;
                                    },
                                },
                            },
                        },
                        cutout: "68%",
                    },
                });
            }
        })
        .catch((err) => console.error("Error loading dashboard chart data:", err));
});
