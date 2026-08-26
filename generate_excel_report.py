import sqlite3
import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList

DB_PATH = 'coffee_shop.db'
EXCEL_PATH = 'coffee_shop_sales_analytics.xlsx'

def build_excel_report():
    if not os.path.exists(DB_PATH):
        print(f"Error: {DB_PATH} not found. Please run setup_db.py first.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    wb = openpyxl.Workbook()
    # Remove default sheet
    wb.remove(wb.active)

    # Styling definitions
    FONT_FAMILY = 'Segoe UI'
    
    header_fill = PatternFill(start_color='1F4E79', end_color='1F4E79', fill_type='solid') # Deep Navy
    header_font = Font(name=FONT_FAMILY, size=11, bold=True, color='FFFFFF')
    
    title_font = Font(name=FONT_FAMILY, size=18, bold=True, color='1F4E79')
    subtitle_font = Font(name=FONT_FAMILY, size=11, italic=True, color='595959')
    section_font = Font(name=FONT_FAMILY, size=13, bold=True, color='1F4E79')
    
    card_title_font = Font(name=FONT_FAMILY, size=10, bold=True, color='595959')
    card_val_font = Font(name=FONT_FAMILY, size=20, bold=True, color='1F4E79')
    card_sub_font = Font(name=FONT_FAMILY, size=9, italic=True, color='7F7F7F')
    card_fill = PatternFill(start_color='F2F4F7', end_color='F2F4F7', fill_type='solid')

    bold_font = Font(name=FONT_FAMILY, size=10, bold=True)
    regular_font = Font(name=FONT_FAMILY, size=10)
    
    border_thin = Side(style='thin', color='D9D9D9')
    border_medium = Side(style='medium', color='1F4E79')
    border_double = Side(style='double', color='1F4E79')

    cell_border = Border(left=border_thin, right=border_thin, top=border_thin, bottom=border_thin)
    card_border = Border(left=border_thin, right=border_thin, top=border_thin, bottom=border_thin)
    total_top_border = Border(top=border_thin, bottom=border_double)

    # ---------------------------------------------------------
    # DATA EXTRACTION
    # ---------------------------------------------------------

    # 1. Executive Summary Metrics
    cursor.execute("""
        SELECT 
            ROUND(SUM(s.quantity * m.price), 2) AS total_revenue,
            SUM(s.quantity) AS total_items_sold,
            COUNT(DISTINCT s.order_id) AS total_orders,
            ROUND(SUM(s.quantity * m.price) / COUNT(DISTINCT s.order_id), 2) AS aov
        FROM sales s
        JOIN menu m ON s.item_id = m.item_id
    """)
    summary_metrics = cursor.fetchone()
    total_revenue, total_items_sold, total_orders, aov = summary_metrics

    # 2. Q1: Top 3 Best-Sellers by Volume
    cursor.execute("""
        SELECT 
            m.item_id,
            m.item_name,
            m.category,
            SUM(s.quantity) AS total_quantity_sold,
            ROUND(SUM(s.quantity * m.price), 2) AS total_revenue
        FROM sales s
        JOIN menu m ON s.item_id = m.item_id
        GROUP BY m.item_id, m.item_name, m.category
        ORDER BY total_quantity_sold DESC
        LIMIT 3
    """)
    q1_data = cursor.fetchall()

    # 3. Q2: Category Breakdown
    cursor.execute("""
        SELECT 
            m.category,
            SUM(s.quantity) AS total_items_sold,
            ROUND(SUM(s.quantity * m.price), 2) AS category_revenue,
            ROUND(
                SUM(s.quantity * m.price) * 100.0 / (
                    SELECT SUM(s2.quantity * m2.price) 
                    FROM sales s2 
                    JOIN menu m2 ON s2.item_id = m2.item_id
                ), 2
            ) AS revenue_percentage
        FROM sales s
        INNER JOIN menu m ON s.item_id = m.item_id
        GROUP BY m.category
        ORDER BY category_revenue DESC
    """)
    q2_data = cursor.fetchall()

    # 4. Q3: Busiest Days
    cursor.execute("""
        SELECT 
            CASE strftime('%w', s.order_date)
                WHEN '0' THEN 'Sunday'
                WHEN '1' THEN 'Monday'
                WHEN '2' THEN 'Tuesday'
                WHEN '3' THEN 'Wednesday'
                WHEN '4' THEN 'Thursday'
                WHEN '5' THEN 'Friday'
                WHEN '6' THEN 'Saturday'
            END AS day_of_week,
            COUNT(DISTINCT s.order_id) AS total_orders,
            SUM(s.quantity) AS items_sold,
            ROUND(SUM(s.quantity * m.price), 2) AS daily_revenue
        FROM sales s
        JOIN menu m ON s.item_id = m.item_id
        GROUP BY day_of_week, strftime('%w', s.order_date)
        ORDER BY daily_revenue DESC
    """)
    q3_data = cursor.fetchall()

    # 5. Q4: Low Performing Items
    cursor.execute("""
        SELECT 
            m.item_id,
            m.item_name,
            m.category,
            m.price,
            COALESCE(SUM(s.quantity), 0) AS total_quantity_sold,
            ROUND(COALESCE(SUM(s.quantity * m.price), 0), 2) AS total_revenue
        FROM menu m
        LEFT JOIN sales s ON m.item_id = s.item_id
        GROUP BY m.item_id, m.item_name, m.category, m.price
        HAVING COALESCE(SUM(s.quantity), 0) < 5
        ORDER BY total_quantity_sold ASC
    """)
    q4_data = cursor.fetchall()

    # 6. Top 5 Items by Revenue (for Excel Bar Chart)
    cursor.execute("""
        SELECT 
            m.item_name,
            m.category,
            SUM(s.quantity) AS total_units_sold,
            ROUND(SUM(s.quantity * m.price), 2) AS item_revenue
        FROM sales s
        JOIN menu m ON s.item_id = m.item_id
        GROUP BY m.item_id, m.item_name, m.category
        ORDER BY item_revenue DESC
        LIMIT 5
    """)
    top5_revenue_data = cursor.fetchall()

    # 7. Raw Joined Sales Data
    cursor.execute("""
        SELECT 
            s.order_id,
            s.order_date,
            m.item_id,
            m.item_name,
            m.category,
            m.price,
            s.quantity,
            ROUND(s.quantity * m.price, 2) AS total_amount
        FROM sales s
        JOIN menu m ON s.item_id = m.item_id
        ORDER BY s.order_id ASC
    """)
    raw_sales_data = cursor.fetchall()


    # =========================================================
    # TAB 1: EXECUTIVE DASHBOARD (1-Page Visual Report)
    # =========================================================
    ws_dash = wb.create_sheet(title='Executive Dashboard')
    ws_dash.views.sheetView[0].showGridLines = True

    # Title Banner
    ws_dash['B2'] = "Coffee Shop Sales & Menu Analytics Dashboard"
    ws_dash['B2'].font = title_font
    ws_dash['B3'] = "Executive Visual Report | Analysis Period: Oct 13 - Oct 26, 2025"
    ws_dash['B3'].font = subtitle_font

    # --- KPI SUMMARY CARDS ---
    # Card 1: Total Revenue (B5:C7)
    ws_dash.merge_cells('B5:C5')
    ws_dash.merge_cells('B6:C6')
    ws_dash.merge_cells('B7:C7')
    ws_dash['B5'] = "TOTAL REVENUE"
    ws_dash['B6'] = total_revenue
    ws_dash['B7'] = "Across 91 total orders"
    
    # Card 2: Total Items Sold (E5:F7)
    ws_dash.merge_cells('E5:F5')
    ws_dash.merge_cells('E6:F6')
    ws_dash.merge_cells('E7:F7')
    ws_dash['E5'] = "TOTAL ITEMS SOLD"
    ws_dash['E6'] = total_items_sold
    ws_dash['E7'] = "13 unique menu items"

    # Card 3: Average Order Value (H5:I7)
    ws_dash.merge_cells('H5:I5')
    ws_dash.merge_cells('H6:I6')
    ws_dash.merge_cells('H7:I7')
    ws_dash['H5'] = "AVG ORDER VALUE (AOV)"
    ws_dash['H6'] = aov
    ws_dash['H7'] = "Per customer transaction"

    # Style KPI Cards
    card_ranges = [('B5', 'B6', 'B7', 'B5:C7', '$#,##0.00'), 
                   ('E5', 'E6', 'E7', 'E5:F7', '#,##0'), 
                   ('H5', 'H6', 'H7', 'H5:I7', '$#,##0.00')]

    for t_cell, v_cell, s_cell, rng, num_fmt in card_ranges:
        ws_dash[t_cell].font = card_title_font
        ws_dash[t_cell].alignment = Alignment(horizontal='center', vertical='center')
        
        ws_dash[v_cell].font = card_val_font
        ws_dash[v_cell].number_format = num_fmt
        ws_dash[v_cell].alignment = Alignment(horizontal='center', vertical='center')
        
        ws_dash[s_cell].font = card_sub_font
        ws_dash[s_cell].alignment = Alignment(horizontal='center', vertical='center')
        
        # Apply background & border to all cells in range
        cols = rng.split(':')
        start_col, start_row = cols[0][0], int(cols[0][1:])
        end_col, end_row = cols[1][0], int(cols[1][1:])
        
        for r in range(start_row, end_row + 1):
            for c_char in range(ord(start_col), ord(end_col) + 1):
                cell = ws_dash[f"{chr(c_char)}{r}"]
                cell.fill = card_fill
                cell.border = card_border

    # --- TABLE 1: Top 5 Best Sellers by Revenue (For Bar Chart Reference) ---
    ws_dash['B10'] = "Top 5 Menu Items by Revenue"
    ws_dash['B10'].font = section_font

    dash_t1_headers = ["Item Name", "Category", "Units Sold", "Revenue ($)"]
    for col_idx, h in enumerate(dash_t1_headers, start=2):
        cell = ws_dash.cell(row=11, column=col_idx, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center' if col_idx > 3 else 'left')

    for row_idx, data in enumerate(top5_revenue_data, start=12):
        ws_dash.cell(row=row_idx, column=2, value=data[0]).font = regular_font # Item
        ws_dash.cell(row=row_idx, column=3, value=data[1]).font = regular_font # Category
        
        c_units = ws_dash.cell(row=row_idx, column=4, value=data[2])
        c_units.font = regular_font
        c_units.number_format = '#,##0'
        c_units.alignment = Alignment(horizontal='right')
        
        c_rev = ws_dash.cell(row=row_idx, column=5, value=data[3])
        c_rev.font = bold_font
        c_rev.number_format = '$#,##0.00'
        c_rev.alignment = Alignment(horizontal='right')

        for col_idx in range(2, 6):
            ws_dash.cell(row=row_idx, column=col_idx).border = cell_border

    # --- TABLE 2: Category Revenue Breakdown (For Pie Chart Reference) ---
    ws_dash['G10'] = "Category Revenue Breakdown"
    ws_dash['G10'].font = section_font

    dash_t2_headers = ["Category", "Units Sold", "Revenue ($)", "Share (%)"]
    for col_idx, h in enumerate(dash_t2_headers, start=7):
        cell = ws_dash.cell(row=11, column=col_idx, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center' if col_idx > 7 else 'left')

    for row_idx, data in enumerate(q2_data, start=12):
        ws_dash.cell(row=row_idx, column=7, value=data[0]).font = bold_font # Category
        
        c_units = ws_dash.cell(row=row_idx, column=8, value=data[1])
        c_units.font = regular_font
        c_units.number_format = '#,##0'
        c_units.alignment = Alignment(horizontal='right')

        c_rev = ws_dash.cell(row=row_idx, column=9, value=data[2])
        c_rev.font = bold_font
        c_rev.number_format = '$#,##0.00'
        c_rev.alignment = Alignment(horizontal='right')

        c_pct = ws_dash.cell(row=row_idx, column=10, value=data[3] / 100.0)
        c_pct.font = regular_font
        c_pct.number_format = '0.0%'
        c_pct.alignment = Alignment(horizontal='right')

        for col_idx in range(7, 11):
            ws_dash.cell(row=row_idx, column=col_idx).border = cell_border

    # --- CREATE NATIVE EXCEL CHARTS ---
    # 1. Bar Chart: Top 5 Best-Selling Items by Revenue
    bar_chart = BarChart()
    bar_chart.type = "col"
    bar_chart.style = 10
    bar_chart.title = "Top 5 Menu Items by Revenue ($)"
    bar_chart.y_axis.title = "Revenue ($)"
    bar_chart.x_axis.title = "Menu Item"
    bar_chart.height = 9.5
    bar_chart.width = 13.5

    data_ref = Reference(ws_dash, min_col=5, min_row=11, max_row=16) # Revenue column
    cats_ref = Reference(ws_dash, min_col=2, min_row=12, max_row=16) # Item names
    bar_chart.add_data(data_ref, titles_from_data=True)
    bar_chart.set_categories(cats_ref)
    bar_chart.legend = None # No legend needed for single series

    ws_dash.add_chart(bar_chart, "B18")

    # 2. Pie Chart: Revenue Breakdown by Category
    pie_chart = PieChart()
    pie_chart.title = "Revenue Breakdown by Category"
    pie_chart.height = 9.5
    pie_chart.width = 12.0

    pie_data = Reference(ws_dash, min_col=9, min_row=11, max_row=14) # Revenue
    pie_cats = Reference(ws_dash, min_col=7, min_row=12, max_row=14) # Category names
    pie_chart.add_data(pie_data, titles_from_data=True)
    pie_chart.set_categories(pie_cats)
    pie_chart.dataLabels = DataLabelList()
    pie_chart.dataLabels.showPercent = True
    pie_chart.dataLabels.showVal = False

    ws_dash.add_chart(pie_chart, "G18")

    # --- EXECUTIVE FINDINGS & RECOMMENDATIONS BLOCK ---
    ws_dash['B34'] = "Key Executive Analytics & Strategic Recommendations"
    ws_dash['B34'].font = section_font

    insights = [
        ("• Best Sellers & Revenue Drivers:", "Iced Caramel Latte is the #1 item by both volume (112 units) and revenue ($616.00). Premium items like Avocado Toast generate high revenue ($535.50) despite lower unit volume."),
        ("• Category Performance:", "Beverages dominate total shop revenue at 46.0% ($1,226.00). Snacks follow at 30.6% ($813.50) driven by high price points, while Bakery accounts for 23.4% ($623.50)."),
        ("• Peak Operating Days:", "Saturdays ($672.50) and Fridays ($576.00) produce 46.9% of all revenue. Staffing and fresh inventory should be maximized Friday through Sunday."),
        ("• Low-Performing Items to Action:", "Veggie Pretzel Bites recorded 0 sales, Herbal Chamomile Tea had 1 sale, and Matcha Cookie had 2 sales. Suggest replacing or bundling these items.")
    ]

    for idx, (head, text) in enumerate(insights, start=35):
        ws_dash.cell(row=idx, column=2, value=head).font = bold_font
        ws_dash.cell(row=idx, column=4, value=text).font = regular_font

    # Set column widths for Dashboard
    ws_dash.column_dimensions['A'].width = 3
    ws_dash.column_dimensions['B'].width = 24
    ws_dash.column_dimensions['C'].width = 16
    ws_dash.column_dimensions['D'].width = 14
    ws_dash.column_dimensions['E'].width = 14
    ws_dash.column_dimensions['F'].width = 4
    ws_dash.column_dimensions['G'].width = 16
    ws_dash.column_dimensions['H'].width = 14
    ws_dash.column_dimensions['I'].width = 15
    ws_dash.column_dimensions['J'].width = 14


    # =========================================================
    # TAB 2: Q1 - TOP BEST-SELLERS
    # =========================================================
    ws_q1 = wb.create_sheet(title='Q1_Top_Bestsellers')
    ws_q1.views.sheetView[0].showGridLines = True

    ws_q1['A1'] = "Question 1: Top 3 Best-Selling Menu Items by Sales Volume"
    ws_q1['A1'].font = title_font
    ws_q1['A2'] = "SQL Query: SUM(quantity), GROUP BY item, ORDER BY total_quantity_sold DESC LIMIT 3"
    ws_q1['A2'].font = subtitle_font

    headers_q1 = ["Item ID", "Item Name", "Category", "Total Units Sold", "Total Revenue ($)"]
    for col_idx, h in enumerate(headers_q1, start=1):
        cell = ws_q1.cell(row=4, column=col_idx, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center' if col_idx not in (2, 3) else 'left')

    for row_idx, row in enumerate(q1_data, start=5):
        ws_q1.cell(row=row_idx, column=1, value=row[0]).alignment = Alignment(horizontal='center')
        ws_q1.cell(row=row_idx, column=2, value=row[1]).font = bold_font
        ws_q1.cell(row=row_idx, column=3, value=row[2])
        
        c_qty = ws_q1.cell(row=row_idx, column=4, value=row[3])
        c_qty.number_format = '#,##0'
        c_qty.alignment = Alignment(horizontal='right')

        c_rev = ws_q1.cell(row=row_idx, column=5, value=row[4])
        c_rev.number_format = '$#,##0.00'
        c_rev.font = bold_font
        c_rev.alignment = Alignment(horizontal='right')

        for c_i in range(1, 6):
            ws_q1.cell(row=row_idx, column=c_i).border = cell_border


    # =========================================================
    # TAB 3: Q2 - CATEGORY BREAKDOWN
    # =========================================================
    ws_q2 = wb.create_sheet(title='Q2_Category_Breakdown')
    ws_q2.views.sheetView[0].showGridLines = True

    ws_q2['A1'] = "Question 2: Revenue & Volume Breakdown by Category"
    ws_q2['A1'].font = title_font
    ws_q2['A2'] = "SQL Query: INNER JOIN menu, SUM(quantity * price), GROUP BY category"
    ws_q2['A2'].font = subtitle_font

    headers_q2 = ["Category", "Total Items Sold", "Category Revenue ($)", "Revenue Percentage (%)"]
    for col_idx, h in enumerate(headers_q2, start=1):
        cell = ws_q2.cell(row=4, column=col_idx, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center' if col_idx != 1 else 'left')

    for row_idx, row in enumerate(q2_data, start=5):
        ws_q2.cell(row=row_idx, column=1, value=row[0]).font = bold_font
        
        c_qty = ws_q2.cell(row=row_idx, column=2, value=row[1])
        c_qty.number_format = '#,##0'
        c_qty.alignment = Alignment(horizontal='right')

        c_rev = ws_q2.cell(row=row_idx, column=3, value=row[2])
        c_rev.number_format = '$#,##0.00'
        c_rev.font = bold_font
        c_rev.alignment = Alignment(horizontal='right')

        c_pct = ws_q2.cell(row=row_idx, column=4, value=row[3] / 100.0)
        c_pct.number_format = '0.0%'
        c_pct.alignment = Alignment(horizontal='right')

        for c_i in range(1, 5):
            ws_q2.cell(row=row_idx, column=c_i).border = cell_border

    # Summary Total Row
    tot_row = len(q2_data) + 5
    ws_q2.cell(row=tot_row, column=1, value="Total").font = bold_font
    ws_q2.cell(row=tot_row, column=2, value=f"=SUM(B5:B{tot_row-1})").font = bold_font
    ws_q2.cell(row=tot_row, column=2).number_format = '#,##0'
    ws_q2.cell(row=tot_row, column=3, value=f"=SUM(C5:C{tot_row-1})").font = bold_font
    ws_q2.cell(row=tot_row, column=3).number_format = '$#,##0.00'
    ws_q2.cell(row=tot_row, column=4, value=f"=SUM(D5:D{tot_row-1})").font = bold_font
    ws_q2.cell(row=tot_row, column=4).number_format = '0.0%'
    
    for c_i in range(1, 5):
        ws_q2.cell(row=tot_row, column=c_i).border = total_top_border


    # =========================================================
    # TAB 4: Q3 - BUSIEST DAYS
    # =========================================================
    ws_q3 = wb.create_sheet(title='Q3_Busiest_Days')
    ws_q3.views.sheetView[0].showGridLines = True

    ws_q3['A1'] = "Question 3: Daily Revenue & Order Volume by Day of Week"
    ws_q3['A1'].font = title_font
    ws_q3['A2'] = "SQL Query: strftime('%w', order_date), COUNT(DISTINCT order_id), SUM(quantity * price)"
    ws_q3['A2'].font = subtitle_font

    headers_q3 = ["Day of Week", "Total Orders", "Items Sold", "Daily Revenue ($)", "Average Order Value ($)"]
    for col_idx, h in enumerate(headers_q3, start=1):
        cell = ws_q3.cell(row=4, column=col_idx, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center' if col_idx != 1 else 'left')

    for row_idx, row in enumerate(q3_data, start=5):
        ws_q3.cell(row=row_idx, column=1, value=row[0]).font = bold_font
        
        c_ord = ws_q3.cell(row=row_idx, column=2, value=row[1])
        c_ord.number_format = '#,##0'
        c_ord.alignment = Alignment(horizontal='right')

        c_qty = ws_q3.cell(row=row_idx, column=3, value=row[2])
        c_qty.number_format = '#,##0'
        c_qty.alignment = Alignment(horizontal='right')

        c_rev = ws_q3.cell(row=row_idx, column=4, value=row[3])
        c_rev.number_format = '$#,##0.00'
        c_rev.font = bold_font
        c_rev.alignment = Alignment(horizontal='right')

        c_aov = ws_q3.cell(row=row_idx, column=5, value=f"=D{row_idx}/B{row_idx}")
        c_aov.number_format = '$#,##0.00'
        c_aov.alignment = Alignment(horizontal='right')

        for c_i in range(1, 6):
            ws_q3.cell(row=row_idx, column=c_i).border = cell_border


    # =========================================================
    # TAB 5: Q4 - LOW PERFORMING ITEMS
    # =========================================================
    ws_q4 = wb.create_sheet(title='Q4_Low_Performers')
    ws_q4.views.sheetView[0].showGridLines = True

    ws_q4['A1'] = "Question 4: Low-Performing Menu Items (< 5 Total Sales)"
    ws_q4['A1'].font = title_font
    ws_q4['A2'] = "SQL Query: LEFT JOIN menu, GROUP BY item, HAVING COALESCE(SUM(quantity), 0) < 5"
    ws_q4['A2'].font = subtitle_font

    headers_q4 = ["Item ID", "Item Name", "Category", "Unit Price ($)", "Total Sales Volume", "Total Revenue ($)"]
    for col_idx, h in enumerate(headers_q4, start=1):
        cell = ws_q4.cell(row=4, column=col_idx, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center' if col_idx not in (2, 3) else 'left')

    for row_idx, row in enumerate(q4_data, start=5):
        ws_q4.cell(row=row_idx, column=1, value=row[0]).alignment = Alignment(horizontal='center')
        ws_q4.cell(row=row_idx, column=2, value=row[1]).font = bold_font
        ws_q4.cell(row=row_idx, column=3, value=row[2])

        c_prc = ws_q4.cell(row=row_idx, column=4, value=row[3])
        c_prc.number_format = '$#,##0.00'
        c_prc.alignment = Alignment(horizontal='right')

        c_qty = ws_q4.cell(row=row_idx, column=5, value=row[4])
        c_qty.number_format = '#,##0'
        c_qty.alignment = Alignment(horizontal='right')
        if row[4] == 0:
            c_qty.font = Font(name=FONT_FAMILY, color='C00000', bold=True) # Red for 0 sales

        c_rev = ws_q4.cell(row=row_idx, column=6, value=row[5])
        c_rev.number_format = '$#,##0.00'
        c_rev.alignment = Alignment(horizontal='right')

        for c_i in range(1, 7):
            ws_q4.cell(row=row_idx, column=c_i).border = cell_border


    # =========================================================
    # TAB 6: RAW SALES DATA
    # =========================================================
    ws_raw = wb.create_sheet(title='Raw_Sales_Data')
    ws_raw.views.sheetView[0].showGridLines = True

    ws_raw['A1'] = "Complete Joined Sales & Menu Transaction Records"
    ws_raw['A1'].font = title_font

    headers_raw = ["Order ID", "Order Date", "Item ID", "Item Name", "Category", "Unit Price ($)", "Quantity", "Total Amount ($)"]
    for col_idx, h in enumerate(headers_raw, start=1):
        cell = ws_raw.cell(row=3, column=col_idx, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center' if col_idx not in (4, 5) else 'left')

    for row_idx, row in enumerate(raw_sales_data, start=4):
        ws_raw.cell(row=row_idx, column=1, value=row[0]).alignment = Alignment(horizontal='center')
        ws_raw.cell(row=row_idx, column=2, value=row[1]).alignment = Alignment(horizontal='center')
        ws_raw.cell(row=row_idx, column=3, value=row[2]).alignment = Alignment(horizontal='center')
        ws_raw.cell(row=row_idx, column=4, value=row[3])
        ws_raw.cell(row=row_idx, column=5, value=row[4])

        c_prc = ws_raw.cell(row=row_idx, column=6, value=row[5])
        c_prc.number_format = '$#,##0.00'
        c_prc.alignment = Alignment(horizontal='right')

        c_qty = ws_raw.cell(row=row_idx, column=7, value=row[6])
        c_qty.number_format = '#,##0'
        c_qty.alignment = Alignment(horizontal='right')

        c_amt = ws_raw.cell(row=row_idx, column=8, value=row[7])
        c_amt.number_format = '$#,##0.00'
        c_amt.alignment = Alignment(horizontal='right')

        for c_i in range(1, 9):
            ws_raw.cell(row=row_idx, column=c_i).border = cell_border


    # Auto-adjust column widths across all sheets
    for ws in wb.worksheets:
        if ws.title == 'Executive Dashboard':
            continue
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                val_str = str(cell.value or '')
                if cell.number_format and '$' in cell.number_format:
                    val_str += '   '
                if len(val_str) > max_len:
                    max_len = len(val_str)
            ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

    # Save Workbook
    wb.save(EXCEL_PATH)
    conn.close()
    print(f"Successfully generated Excel visual report: '{EXCEL_PATH}'")

if __name__ == '__main__':
    build_excel_report()
