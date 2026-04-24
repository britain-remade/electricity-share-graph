import os
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")

import pandas as pd
import matplotlib.patheffects as pe
from matplotlib import pyplot as plt
from matplotlib import ticker
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from create_brm_line_chart import (
    BR_BLACK,
    BR_NAVY,
    BR_RED,
    BR_WHITE,
    GRID_GREY,
    brand_font,
    prepare_logo_image,
    register_fonts,
    wrap_text_to_figure_width,
)


SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent

DATA_DIR = ROOT_DIR / "raw-data" / "electricity-share"
PNG_DIR = ROOT_DIR / "charts" / "png" / "electricity-share"
ANNUAL_DATA_PATH = DATA_DIR / "data_annual_1990_2024.csv"
CATCHUP_DATA_PATH = DATA_DIR / "data_uk_catchup.csv"

OUTPUT_LEVELS = PNG_DIR / "brm_electricity_share_levels_2000_2024.png"
OUTPUT_LEVELS_INDEX_STYLE = PNG_DIR / "brm_electricity_share_levels_2000_2024_index_label_style.png"
OUTPUT_CHANGE = PNG_DIR / "brm_electricity_share_change_since_2000.png"
OUTPUT_UK = PNG_DIR / "brm_uk_electricity_share_2000_2024.png"
OUTPUT_TABLE = PNG_DIR / "brm_uk_electricity_share_catchup_table.png"

SUBTITLE_GREY = "#5B5F69"
BACKGROUND_LINE = "#C6CAD0"
PALE_RED = "#F4D9DC"
PALE_GREY = "#F7F7F8"
PALE_NAVY = "#E7EBF5"

LEVEL_DISPLAY_COUNTRIES = [
    "Sweden",
    "Norway",
    "France",
    "China",
    "United Kingdom",
]

CHANGE_DISPLAY_COUNTRIES = [
    "Sweden",
    "France",
    "China",
    "United Kingdom",
]

COUNTRY_LABELS = {
    "Sweden": "Sweden",
    "Norway": "Norway",
    "France": "France",
    "China": "China",
    "United States": "United States",
    "Germany": "Germany",
    "United Kingdom": "United Kingdom",
}

COUNTRY_COLORS = {
    "Sweden": "#116DAA",
    "Norway": "#0F2F6E",
    "France": "#0E5BA8",
    "China": "#E12A0A",
    "United States": "#43437E",
    "Germany": "#FFC400",
    "United Kingdom": BR_RED,
}

COUNTRY_STYLES = {
    "United Kingdom": {"linestyle": "-", "linewidth": 3.0},
    "China": {"linestyle": "-", "linewidth": 2.7},
    "France": {"linestyle": "-", "linewidth": 2.7},
    "Sweden": {"linestyle": "-", "linewidth": 2.8},
    "Norway": {"linestyle": "-", "linewidth": 2.8},
}

LEVEL_LABEL_ORDER = [
    "Sweden",
    "Norway",
    "France",
    "China",
    "United Kingdom",
]

CHANGE_LABEL_ORDER = [
    "Sweden",
    "China",
    "France",
    "United Kingdom",
]

BACKGROUND_EXCLUSIONS = {"Iceland", "Lithuania", "Luxembourg"}


def add_compact_logo(fig, logo_img, rect=(0.755, 0.818, 0.18, 0.085)) -> None:
    logo_ax = fig.add_axes(rect, anchor="NE", zorder=10)
    logo_ax.imshow(logo_img)
    logo_ax.axis("off")


def load_annual_data() -> pd.DataFrame:
    if not ANNUAL_DATA_PATH.exists():
        raise FileNotFoundError(f"Missing dataset: {ANNUAL_DATA_PATH}")

    df = pd.read_csv(ANNUAL_DATA_PATH)
    df["Year"] = pd.to_numeric(df["Year"], errors="coerce")
    df["ElecSharePct"] = pd.to_numeric(df["ElecSharePct"], errors="coerce")
    df = df.dropna(subset=["Country", "Year", "ElecSharePct"]).copy()
    df["Year"] = df["Year"].astype(int)
    return df.sort_values(["Country", "Year"]).reset_index(drop=True)


def load_catchup_data() -> pd.DataFrame:
    if not CATCHUP_DATA_PATH.exists():
        raise FileNotFoundError(f"Missing dataset: {CATCHUP_DATA_PATH}")

    df = pd.read_csv(CATCHUP_DATA_PATH)
    rename_map = {
        "China (current, 2024)": "China",
        "Japan (current, 2024)": "Japan",
        "United States (current, 2024)": "United States",
        "Germany (current, 2024)": "Germany",
        "France (current, 2024)": "France",
        "Sweden (current, 2024)": "Sweden",
        "Norway (current, 2024)": "Norway",
        "CCC-implied Net Zero (primary-energy equivalent, ~50%)": "CCC Net Zero (~50%)",
    }
    df["TargetShort"] = df["Target"].replace(rename_map)
    return df


def compute_change_since_2000(df: pd.DataFrame) -> pd.DataFrame:
    baseline = (
        df[df["Year"] == 2000][["Country", "ElecSharePct"]]
        .rename(columns={"ElecSharePct": "Baseline2000"})
        .copy()
    )
    out = df.merge(baseline, on="Country", how="inner")
    out["ChangeSince2000"] = out["ElecSharePct"] - out["Baseline2000"]
    return out


def create_brand_figure(
    title: str,
    subtitle: str,
    figsize=(14, 9),
    chart_rect=(0.08, 0.19, 0.84, 0.56),
    show_logo: bool = True,
    logo_rect=(0.755, 0.818, 0.18, 0.085),
):
    plt.close("all")
    fig = plt.figure(figsize=figsize, facecolor=BR_WHITE)
    ax = fig.add_axes(chart_rect, facecolor=BR_WHITE)

    fig.add_artist(
        Line2D(
            [0.04, 0.96],
            [0.94, 0.94],
            transform=fig.transFigure,
            color=BR_NAVY,
            linewidth=1.6,
        )
    )

    title_font = brand_font("bold", 24)
    subtitle_font = brand_font("regular", 16)

    text_x = 0.08
    max_text_width = 0.63 if show_logo else 0.82

    wrapped_title = wrap_text_to_figure_width(fig, title, title_font, max_text_width)
    title_artist = fig.text(
        text_x,
        0.895,
        wrapped_title,
        ha="left",
        va="top",
        color=BR_BLACK,
        fontproperties=title_font,
        linespacing=1.05,
    )

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    title_bbox = title_artist.get_window_extent(renderer=renderer).transformed(
        fig.transFigure.inverted()
    )

    wrapped_subtitle = wrap_text_to_figure_width(
        fig,
        subtitle,
        subtitle_font,
        max_text_width,
    )
    fig.text(
        text_x,
        title_bbox.y0 - 0.010,
        wrapped_subtitle,
        ha="left",
        va="top",
        color=SUBTITLE_GREY,
        fontproperties=subtitle_font,
        linespacing=1.1,
    )

    if show_logo:
        logo_img = prepare_logo_image()
        if logo_img is not None:
            add_compact_logo(fig, logo_img, logo_rect)

    return fig, ax


def finish_chart(
    fig,
    output_path: Path,
    source_lines,
) -> None:
    source_y = 0.055
    line_gap = 0.024
    for index, line in enumerate(source_lines):
        fig.text(
            0.08,
            source_y - index * line_gap,
            line,
            ha="left",
            va="bottom",
            color=BR_NAVY,
            alpha=0.75,
            fontproperties=brand_font("regular", 11),
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=220, bbox_inches="tight", facecolor=BR_WHITE)
    plt.close(fig)


def style_axis(ax) -> None:
    ax.grid(axis="y", color=GRID_GREY, linewidth=0.85, alpha=0.9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(axis="both", colors=BR_BLACK, labelsize=12)
    for label in ax.get_xticklabels():
        label.set_fontproperties(brand_font("regular", 12))
    for label in ax.get_yticklabels():
        label.set_fontproperties(brand_font("regular", 12))


def percent_formatter(value, _pos):
    return f"{value:.0f}%"


def resolve_label_positions(values_by_country, order, lower, upper, min_gap):
    positions = {}
    current_upper = upper
    for country in order:
        desired = values_by_country[country]
        y = min(desired, current_upper)
        positions[country] = y
        current_upper = y - min_gap

    if not positions:
        return positions

    minimum_position = min(positions.values())
    if minimum_position < lower:
        shift = lower - minimum_position
        for country in positions:
            positions[country] += shift
    return positions


def plot_background_lines(ax, df: pd.DataFrame, value_col: str, display_countries) -> None:
    for country, group in df.groupby("Country", sort=True):
        if country in display_countries or country in BACKGROUND_EXCLUSIONS:
            continue
        ax.plot(
            group["Year"],
            group[value_col],
            color=BACKGROUND_LINE,
            linewidth=0.95,
            alpha=0.95,
            zorder=1,
        )


def plot_highlight_lines(ax, df: pd.DataFrame, value_col: str, display_countries) -> None:
    for country in display_countries:
        series = df[df["Country"] == country].copy()
        style = COUNTRY_STYLES[country]
        ax.plot(
            series["Year"],
            series[value_col],
            color=COUNTRY_COLORS[country],
            linewidth=style["linewidth"],
            linestyle=style["linestyle"],
            solid_capstyle="round",
            zorder=3,
        )


def add_end_labels(
    ax,
    df: pd.DataFrame,
    value_col: str,
    order,
    lower,
    upper,
    min_gap,
    elbow_dx=0.10,
    leader_dx=0.28,
    text_dx=0.34,
) -> None:
    last_values = {}
    end_year = float(df["Year"].max())
    for country in order:
        series = df[df["Country"] == country].sort_values("Year")
        last_values[country] = float(series.iloc[-1][value_col])

    positions = resolve_label_positions(last_values, order, lower, upper, min_gap)
    for country in order:
        end_y = last_values[country]
        label_y = positions[country]
        ax.scatter([end_year], [end_y], color=COUNTRY_COLORS[country], s=22, zorder=4)
        ax.plot(
            [end_year, end_year + elbow_dx],
            [end_y, end_y],
            color=COUNTRY_COLORS[country],
            linewidth=1.15,
            alpha=0.95,
            clip_on=False,
            zorder=4,
        )
        ax.plot(
            [end_year + elbow_dx, end_year + leader_dx],
            [end_y, label_y],
            color=COUNTRY_COLORS[country],
            linewidth=1.15,
            alpha=0.95,
            clip_on=False,
            zorder=4,
        )
        text = ax.text(
            end_year + text_dx,
            label_y,
            COUNTRY_LABELS[country],
            ha="left",
            va="center",
            color=COUNTRY_COLORS[country],
            fontproperties=brand_font("bold", 13),
            clip_on=False,
            zorder=5,
        )
        text.set_path_effects([pe.withStroke(linewidth=4.0, foreground=BR_WHITE)])


def add_boxed_end_labels(
    ax,
    df: pd.DataFrame,
    value_col: str,
    order,
    lower,
    upper,
    min_gap,
    elbow_dx=0.03,
    leader_dx=0.07,
    text_dx=0.09,
) -> None:
    last_values = {}
    end_year = float(df["Year"].max())
    for country in order:
        series = df[df["Country"] == country].sort_values("Year")
        last_values[country] = float(series.iloc[-1][value_col])

    positions = resolve_label_positions(last_values, order, lower, upper, min_gap)
    for country in order:
        end_y = last_values[country]
        label_y = positions[country]
        ax.scatter([end_year], [end_y], color=COUNTRY_COLORS[country], s=22, zorder=5)
        ax.plot(
            [end_year, end_year + elbow_dx],
            [end_y, end_y],
            color=COUNTRY_COLORS[country],
            linewidth=1.15,
            alpha=0.95,
            clip_on=False,
            zorder=5,
        )
        ax.plot(
            [end_year + elbow_dx, end_year + leader_dx],
            [end_y, label_y],
            color=COUNTRY_COLORS[country],
            linewidth=1.15,
            alpha=0.95,
            clip_on=False,
            zorder=5,
        )
        ax.text(
            end_year + text_dx,
            label_y,
            COUNTRY_LABELS[country].upper(),
            ha="left",
            va="center",
            color=BR_WHITE,
            fontproperties=brand_font("heavy", 10.5),
            bbox={
                "boxstyle": "square,pad=0.16",
                "facecolor": COUNTRY_COLORS[country],
                "edgecolor": COUNTRY_COLORS[country],
            },
            clip_on=False,
            zorder=7,
        )


def create_levels_chart(
    df: pd.DataFrame,
    output_path: Path = OUTPUT_LEVELS,
    boxed_labels: bool = False,
) -> None:
    df = df[(df["Year"] >= 2000) & (df["Year"] <= 2024)].copy()
    fig, ax = create_brand_figure(
        "Britain is still stuck in the electrification slow lane",
        "Electricity Share of Primary Energy Consumption, 2000-2024, OECD + China",
        chart_rect=(0.08, 0.155, 0.78 if boxed_labels else 0.70, 0.64),
    )

    plot_background_lines(ax, df, "ElecSharePct", LEVEL_DISPLAY_COUNTRIES)
    plot_highlight_lines(ax, df, "ElecSharePct", LEVEL_DISPLAY_COUNTRIES)

    ax.set_xlim(2000, 2024)
    ax.set_ylim(0, 55)
    ax.set_xticks([2000, 2005, 2010, 2015, 2020, 2024])
    ax.set_yticks([0, 10, 20, 30, 40, 50])
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(percent_formatter))
    ax.set_ylabel(
        "Share of primary energy (%)",
        color=BR_BLACK,
        fontproperties=brand_font("regular", 15),
    )
    style_axis(ax)
    if boxed_labels:
        add_boxed_end_labels(
            ax,
            df,
            "ElecSharePct",
            LEVEL_LABEL_ORDER,
            lower=6.8,
            upper=50.8,
            min_gap=2.75,
            elbow_dx=0.03,
            leader_dx=0.07,
            text_dx=0.09,
        )
    else:
        add_end_labels(
            ax,
            df,
            "ElecSharePct",
            LEVEL_LABEL_ORDER,
            lower=6.8,
            upper=50.8,
            min_gap=2.45,
            elbow_dx=0.10,
            leader_dx=0.30,
            text_dx=0.36,
        )

    finish_chart(
        fig,
        output_path,
        [
            "Source: Our World in Data, based on Ember (2026) and Energy Institute Statistical Review of World Energy (2025).",
            "Primary energy uses the substitution method. Lithuania and Luxembourg excluded from chart backgrounds due to data artefacts. Iceland was excluded.",
        ],
    )


def create_change_chart(df: pd.DataFrame) -> None:
    df = df[(df["Year"] >= 2000) & (df["Year"] <= 2024)].copy()
    fig, ax = create_brand_figure(
        "Britain has barely closed the electrification gap",
        "Change from each country's 2000 baseline. OECD members + China, 2000-2024.",
        chart_rect=(0.08, 0.19, 0.64, 0.58),
    )

    plot_background_lines(ax, df, "ChangeSince2000", CHANGE_DISPLAY_COUNTRIES)
    plot_highlight_lines(ax, df, "ChangeSince2000", CHANGE_DISPLAY_COUNTRIES)

    ax.axhline(0, color=BR_BLACK, linewidth=0.9, alpha=0.75, zorder=2)
    ax.set_xlim(2000, 2024)
    ax.set_ylim(-10.5, 28.5)
    ax.set_xticks([2000, 2005, 2010, 2015, 2020, 2024])
    ax.set_yticks([-10, -5, 0, 5, 10, 15, 20, 25])
    ax.set_ylabel(
        "Change since 2000 (percentage points)",
        color=BR_BLACK,
        fontproperties=brand_font("regular", 15),
    )
    style_axis(ax)
    add_end_labels(
        ax,
        df,
        "ChangeSince2000",
        CHANGE_LABEL_ORDER,
        lower=2.4,
        upper=12.8,
        min_gap=2.15,
        elbow_dx=0.10,
        leader_dx=0.30,
        text_dx=0.36,
    )

    finish_chart(
        fig,
        OUTPUT_CHANGE,
        [
            "Source: Our World in Data, based on Ember (2026) and Energy Institute Statistical Review of World Energy (2025).",
            "Primary energy uses the substitution method. Lithuania and Luxembourg excluded from chart backgrounds due to data artefacts. Iceland was excluded.",
        ],
    )


def uk_period_summary(uk_df: pd.DataFrame, start_year: int) -> tuple[str, float]:
    start_value = float(uk_df.loc[uk_df["Year"] == start_year, "ElecSharePct"].iloc[0])
    end_value = float(uk_df.loc[uk_df["Year"] == 2024, "ElecSharePct"].iloc[0])
    years = 2024 - start_year
    change = end_value - start_value
    if years == 0:
        rate = 0.0
    else:
        rate = change / years
    return (
        f"Since {start_year}: {change:+.1f}pp ({rate:+.2f} pp/yr)",
        change,
    )


def add_uk_chart_callout(fig, uk_df: pd.DataFrame) -> None:
    rows = [
        uk_period_summary(uk_df, 2000)[0],
        uk_period_summary(uk_df, 2010)[0],
        uk_period_summary(uk_df, 2015)[0],
        uk_period_summary(uk_df, 2020)[0],
    ]
    rows[-1] = rows[-1].replace("(-0.27 pp/yr)", "(gone backwards)")
    fig.text(
        0.105,
        0.63,
        "\n".join(rows),
        ha="left",
        va="top",
        color=BR_BLACK,
        fontproperties=brand_font("regular", 12),
        linespacing=1.25,
        bbox={
            "boxstyle": "round,pad=0.45",
            "facecolor": BR_WHITE,
            "edgecolor": "#AEB3BB",
            "linewidth": 0.8,
        },
    )


def create_uk_chart(df: pd.DataFrame) -> None:
    uk_df = df[(df["Country"] == "United Kingdom") & (df["Year"] >= 2000) & (df["Year"] <= 2024)].copy()
    fig, ax = create_brand_figure(
        "Britain's electrification progress is stalling out",
        "UK electricity share of primary energy consumption, 2000-2024.",
    )

    ax.fill_between(
        uk_df["Year"],
        uk_df["ElecSharePct"],
        14.0,
        color=BR_RED,
        alpha=0.15,
        zorder=1,
    )
    ax.plot(
        uk_df["Year"],
        uk_df["ElecSharePct"],
        color=BR_RED,
        linewidth=2.8,
        zorder=3,
        solid_capstyle="round",
    )

    annotation_offsets = {
        2000: (-0.96, 0.22),
        2010: (-0.32, 0.22),
        2015: (-0.50, 0.26),
        2020: (-0.46, 0.26),
        2022: (-0.30, 0.26),
        2024: (-0.98, 0.22),
    }
    for year, (dx, dy) in annotation_offsets.items():
        row = uk_df.loc[uk_df["Year"] == year].iloc[0]
        ax.scatter([row["Year"]], [row["ElecSharePct"]], color=BR_RED, s=48, zorder=4)
        text = ax.text(
            row["Year"] + dx,
            row["ElecSharePct"] + dy,
            f"{row['ElecSharePct']:.1f}%",
            color=BR_RED,
            ha="left",
            va="bottom",
            fontproperties=brand_font("bold", 13),
        )
        text.set_path_effects([pe.withStroke(linewidth=4.0, foreground=BR_WHITE)])

    ax.set_xlim(1999.5, 2024)
    ax.set_ylim(14, 21.2)
    ax.set_xticks([2000, 2005, 2010, 2015, 2020, 2024])
    ax.set_yticks([14, 15, 16, 17, 18, 19, 20, 21])
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(percent_formatter))
    ax.set_ylabel(
        "Share of primary energy (%)",
        color=BR_BLACK,
        fontproperties=brand_font("regular", 15),
    )
    style_axis(ax)
    add_uk_chart_callout(fig, uk_df)

    finish_chart(
        fig,
        OUTPUT_UK,
        [
            "Source: Our World in Data, based on Ember (2026) and Energy Institute Statistical Review of World Energy (2025).",
            "Primary energy uses the substitution method.",
        ],
    )


def draw_table(ax, df: pd.DataFrame) -> None:
    ax.set_axis_off()

    columns = [
        ("Target", 0.45),
        ("Level", 0.11),
        ("Gap\n(pp)", 0.10),
        ("Years at UK\n2000-24 pace", 0.20),
        ("Arrive\nyear", 0.14),
    ]
    total_width = sum(width for _label, width in columns)
    columns = [(label, width / total_width) for label, width in columns]

    left = 0.0
    table_top = 1.0
    row_height = 1.0 / (len(df) + 1)

    x_positions = [left]
    for _label, width in columns:
        x_positions.append(x_positions[-1] + width)

    for index, (label, _width) in enumerate(columns):
        x0 = x_positions[index]
        x1 = x_positions[index + 1]
        ax.add_patch(
            Rectangle(
                (x0, table_top - row_height),
                x1 - x0,
                row_height,
                facecolor=BR_NAVY,
                edgecolor=BR_BLACK,
                linewidth=1.2,
            )
        )
        ax.text(
            (x0 + x1) / 2,
            table_top - row_height / 2,
            label,
            ha="center",
            va="center",
            color=BR_WHITE,
            fontproperties=brand_font("bold", 12.5),
        )

    for row_index, (_, row) in enumerate(df.iterrows(), start=1):
        y0 = table_top - (row_index + 1) * row_height
        if row_index == 1:
            fill = PALE_RED
        else:
            fill = BR_WHITE

        for col_index in range(len(columns)):
            x0 = x_positions[col_index]
            x1 = x_positions[col_index + 1]
            ax.add_patch(
                Rectangle(
                    (x0, y0),
                    x1 - x0,
                    row_height,
                    facecolor=fill,
                    edgecolor="#1F2430",
                    linewidth=0.85,
                )
            )

        values = [
            row["TargetShort"],
            f"{row['Target_pct']:.1f}%",
            f"{row['Gap_pp']:.1f}",
            f"{int(round(row['Years_UK rate since 2000']))}",
            f"{int(round(row['Arrive_UK rate since 2000']))}",
        ]

        for col_index, value in enumerate(values):
            x0 = x_positions[col_index]
            x1 = x_positions[col_index + 1]
            ha = "left" if col_index == 0 else "center"
            x_text = x0 + 0.02 if col_index == 0 else (x0 + x1) / 2
            ax.text(
                x_text,
                y0 + row_height / 2,
                value,
                ha=ha,
                va="center",
                color=BR_BLACK,
                fontproperties=brand_font("regular", 12.5),
            )


def create_catchup_table(df: pd.DataFrame) -> None:
    fig, ax = create_brand_figure(
        "At this pace, Britain will take decades to catch up",
        "If the UK's 2000-2024 pace continues and peer countries stand still.",
        chart_rect=(0.08, 0.17, 0.84, 0.60),
    )
    ax.set_axis_off()

    fig.text(
        0.08,
        0.69,
        "UK 2024 electricity share: 17.5%",
        ha="left",
        va="center",
        color=BR_WHITE,
        fontproperties=brand_font("bold", 12.5),
        bbox={
            "boxstyle": "round,pad=0.30",
            "facecolor": BR_RED,
            "edgecolor": BR_RED,
        },
    )

    table_ax = fig.add_axes([0.08, 0.18, 0.84, 0.48])
    draw_table(table_ax, df)

    finish_chart(
        fig,
        OUTPUT_TABLE,
        [
            "Source: raw-data/electricity-share/data_uk_catchup.csv.",
            "Catch-up calculations are linear extrapolations of the UK's 2000-2024 average annual change.",
        ],
    )


def main() -> None:
    register_fonts()

    annual_df = load_annual_data()
    change_df = compute_change_since_2000(annual_df)
    catchup_df = load_catchup_data()

    create_levels_chart(annual_df)
    create_levels_chart(annual_df, output_path=OUTPUT_LEVELS_INDEX_STYLE, boxed_labels=True)
    create_change_chart(change_df)
    create_uk_chart(annual_df)
    create_catchup_table(catchup_df)

    print(f"Wrote {OUTPUT_LEVELS}")
    print(f"Wrote {OUTPUT_LEVELS_INDEX_STYLE}")
    print(f"Wrote {OUTPUT_CHANGE}")
    print(f"Wrote {OUTPUT_UK}")
    print(f"Wrote {OUTPUT_TABLE}")


if __name__ == "__main__":
    main()
