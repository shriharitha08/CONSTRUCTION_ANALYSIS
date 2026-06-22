import os
import uuid
import logging
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from django.shortcuts import render
from django.conf import settings
from .db import get_collection

logger = logging.getLogger(__name__)


# ── Helpers ────────────────────────────────────────────────────────────────────

def _parse_min_price(raw):
    if not raw:
        return None, None
    try:
        value = float(raw)
        if value < 0:
            return None, "Minimum price cannot be negative."
        return value, None
    except ValueError:
        return None, "Invalid price — please enter a number (e.g. 200000)."


def _safe_get_collection():
    try:
        return get_collection(), None
    except RuntimeError as e:
        logger.error("DB error in view: %s", e)
        return None, "Server error: cannot connect to the database. Please try again later."
    except Exception as e:
        logger.error("Unexpected DB error: %s", e)
        return None, "An unexpected server error occurred. Please try again later."


def _save_figure(fig):
    """Save a matplotlib figure to static/images/ and return its URL."""
    images_dir = os.path.join(settings.BASE_DIR, 'static', 'images')
    os.makedirs(images_dir, exist_ok=True)
    filename = f'graph_{uuid.uuid4().hex[:8]}.png'
    fig.savefig(os.path.join(images_dir, filename), dpi=100, bbox_inches='tight')
    plt.close(fig)
    return f'/static/images/{filename}'


def _generate_graphs(results):
    """
    Generate 2 graphs from filtered results using pandas + numpy + matplotlib.

    Graph 1 — Bar chart : Average price per location (using pandas groupby + numpy mean)
    Graph 2 — Scatter   : Area (sqft) vs Price with a numpy trend line

    Returns (graph1_url, graph2_url, error_message).
    Any of the URLs can be None if that graph fails.
    """
    # Build a pandas DataFrame from the results
    df = pd.DataFrame(results)

    required = {'location', 'price_usd', 'area_sqft'}
    if not required.issubset(df.columns):
        return None, None, "Required fields missing for visualization."

    df['price_usd']  = pd.to_numeric(df['price_usd'],  errors='coerce')
    df['area_sqft']  = pd.to_numeric(df['area_sqft'],  errors='coerce')
    df = df.dropna(subset=['price_usd', 'area_sqft'])

    if df.empty:
        return None, None, "No numeric data available for visualization."

    graph1_url = None
    graph2_url = None
    error = None

    # ── Graph 1: Bar chart — Average price per location ───────────────────────
    try:
        avg_price = (
            df.groupby('location')['price_usd']
            .mean()                          # pandas groupby mean
            .sort_values(ascending=False)
            .head(10)
        )

        locations = avg_price.index.tolist()
        prices    = avg_price.values          # numpy array

        # Use numpy to compute a reference line (overall mean)
        overall_mean = np.mean(prices)

        colors = ['#2c7be5' if p >= overall_mean else '#4A90D9' for p in prices]

        fig, ax = plt.subplots(figsize=(11, 5))
        bars = ax.bar(locations, prices, color=colors, edgecolor='white', linewidth=0.8, zorder=3)

        # Numpy mean reference line
        ax.axhline(overall_mean, color='#e74c3c', linestyle='--',
                   linewidth=1.5, label=f'Avg: ${overall_mean:,.0f}', zorder=4)

        # Value labels on bars
        for bar, val in zip(bars, prices):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + overall_mean * 0.01,
                    f'${val:,.0f}', ha='center', va='bottom', fontsize=7.5, color='#333')

        ax.set_title('Average Property Price by Location (Top 10)',
                     fontsize=13, fontweight='bold', color='#2c3e50', pad=14)
        ax.set_xlabel('Location', fontsize=10, color='#555')
        ax.set_ylabel('Average Price (USD)', fontsize=10, color='#555')
        ax.tick_params(axis='x', rotation=40, labelsize=8)
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'${x:,.0f}'))
        ax.set_facecolor('#f8f9fa')
        fig.patch.set_facecolor('#ffffff')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(axis='y', linestyle='--', alpha=0.4, zorder=0)
        ax.legend(fontsize=9)
        plt.tight_layout()

        graph1_url = _save_figure(fig)

    except Exception as e:
        logger.error("Graph 1 failed: %s", e)
        plt.close('all')

    # ── Graph 2: Scatter — Area vs Price with numpy trend line ────────────────
    try:
        x = df['area_sqft'].values.astype(float)   # numpy array
        y = df['price_usd'].values.astype(float)   # numpy array

        # numpy polyfit for linear trend line
        coeffs    = np.polyfit(x, y, deg=1)
        trend_fn  = np.poly1d(coeffs)
        x_line    = np.linspace(x.min(), x.max(), 200)
        y_line    = trend_fn(x_line)

        # numpy correlation coefficient
        corr = np.corrcoef(x, y)[0, 1]

        fig, ax = plt.subplots(figsize=(11, 5))

        scatter = ax.scatter(
            x, y,
            c=y, cmap='Blues', edgecolors='#4A90D9',
            linewidths=0.5, alpha=0.8, s=60, zorder=3
        )
        ax.plot(x_line, y_line, color='#e74c3c', linewidth=2,
                linestyle='--', label=f'Trend line (r={corr:.2f})', zorder=4)

        plt.colorbar(scatter, ax=ax, label='Price (USD)')

        ax.set_title('Property Area vs Price (with Trend Line)',
                     fontsize=13, fontweight='bold', color='#2c3e50', pad=14)
        ax.set_xlabel('Area (sqft)', fontsize=10, color='#555')
        ax.set_ylabel('Price (USD)', fontsize=10, color='#555')
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'${x:,.0f}'))
        ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x:,.0f}'))
        ax.set_facecolor('#f8f9fa')
        fig.patch.set_facecolor('#ffffff')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(linestyle='--', alpha=0.4, zorder=0)
        ax.legend(fontsize=9)
        plt.tight_layout()

        graph2_url = _save_figure(fig)

    except Exception as e:
        logger.error("Graph 2 failed: %s", e)
        plt.close('all')

    if not graph1_url and not graph2_url:
        error = "No data available for visualization."

    return graph1_url, graph2_url, error


# ── Views ──────────────────────────────────────────────────────────────────────

def home(request):
    collection, db_error = _safe_get_collection()

    if db_error:
        return render(request, 'realestate_app/home.html', {'db_error': db_error})

    try:
        total   = collection.count_documents({})
        sample  = list(collection.find({}, {'_id': 0}).limit(5))
        columns = list(sample[0].keys()) if sample else []
        context = {
            'total_records': total,
            'columns': columns,
            'sample_rows': sample,
            'db_empty': total == 0,
        }
    except Exception as e:
        logger.error("Error loading home page data: %s", e)
        context = {'db_error': "Failed to load dataset. Please try again later."}

    return render(request, 'realestate_app/home.html', context)


def search(request):
    collection, db_error = _safe_get_collection()
    options = {}
    if not db_error:
        try:
            options = {
                'locations':      sorted(collection.distinct('location')),
                'countries':      sorted(collection.distinct('country')),
                'property_types': sorted(collection.distinct('property_type')),
                'view_types':     sorted(collection.distinct('view_type')),
                'years':          sorted(collection.distinct('year_built'), reverse=True),
            }
        except Exception as e:
            logger.error("Failed to load filter options: %s", e)
    return render(request, 'realestate_app/search.html', {'options': options, 'db_error': db_error})


def result(request):
    # ── Read all filters ──────────────────────────────────────────────────────
    location      = request.GET.get('location', '').strip()
    country       = request.GET.get('country', '').strip()
    property_type = request.GET.get('property_type', '').strip()
    view_type     = request.GET.get('view_type', '').strip()
    year          = request.GET.get('year', '').strip()
    area_min      = request.GET.get('area_min', '').strip()
    area_max      = request.GET.get('area_max', '').strip()
    raw_price     = request.GET.get('min_price', '').strip()

    # ── Validate price ────────────────────────────────────────────────────────
    min_price, price_error = _parse_min_price(raw_price)
    if price_error:
        collection, _ = _safe_get_collection()
        options = {}
        if collection:
            try:
                options = {
                    'locations':      sorted(collection.distinct('location')),
                    'countries':      sorted(collection.distinct('country')),
                    'property_types': sorted(collection.distinct('property_type')),
                    'view_types':     sorted(collection.distinct('view_type')),
                    'years':          sorted(collection.distinct('year_built'), reverse=True),
                }
            except Exception:
                pass
        return render(request, 'realestate_app/search.html', {
            'price_error': price_error,
            'options': options,
            'prev': request.GET,
        })

    # ── Database query ────────────────────────────────────────────────────────
    collection, db_error = _safe_get_collection()
    if db_error:
        return render(request, 'realestate_app/result.html', {'db_error': db_error})

    try:
        query = {}
        if location:      query['location']      = {'$regex': location,      '$options': 'i'}
        if country:       query['country']        = {'$regex': country,       '$options': 'i'}
        if property_type: query['property_type']  = property_type
        if view_type:     query['view_type']       = view_type
        if year:          query['year_built']      = int(year)
        if min_price is not None:
            query['price_usd'] = {'$gte': min_price}
        if area_min or area_max:
            area_q = {}
            if area_min: area_q['$gte'] = float(area_min)
            if area_max: area_q['$lte'] = float(area_max)
            query['area_sqft'] = area_q

        results = list(collection.find(query, {'_id': 0}))

    except Exception as e:
        logger.error("Query error: %s", e)
        return render(request, 'realestate_app/result.html', {
            'db_error': "Failed to fetch results. Please try again later.",
        })

    # ── Graphs ────────────────────────────────────────────────────────────────
    # Store results in session so graphs view can use them
    request.session['graph_results'] = results
    request.session['graph_filters'] = {
        'location': location, 'country': country,
        'property_type': property_type, 'view_type': view_type,
        'year': year, 'area_min': area_min, 'area_max': area_max,
        'min_price': raw_price,
    }

    context = {
        'results':  results,
        'count':    len(results),
        'has_data': len(results) > 0,
        'filters': {
            'location': location, 'country': country,
            'property_type': property_type, 'view_type': view_type,
            'year': year, 'area_min': area_min, 'area_max': area_max,
            'min_price': raw_price,
        },
    }
    return render(request, 'realestate_app/result.html', context)


def graphs(request):
    results = request.session.get('graph_results', [])
    filters = request.session.get('graph_filters', {})

    graph1_url = graph2_url = graph_error = None

    if results:
        graph1_url, graph2_url, graph_error = _generate_graphs(results)
    else:
        graph_error = "No data available. Please run a search first."

    context = {
        'graph1_url':  graph1_url,
        'graph2_url':  graph2_url,
        'graph_error': graph_error,
        'filters':     filters,
        'count':       len(results),
    }
    return render(request, 'realestate_app/graphs.html', context)
