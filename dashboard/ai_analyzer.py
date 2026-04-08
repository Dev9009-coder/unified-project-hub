"""
AI Data Analyzer - Automatic Dashboard Generator
Analyzes data and automatically creates Power BI style dashboards
"""

import pandas as pd
import numpy as np
from datetime import datetime
import json
from typing import Dict, List, Any
from collections import Counter


class AIDataAnalyzer:
    """AI Brain for automatic dashboard generation"""
    
    def __init__(self):
        self.data = None
        self.file_path = None
        self.analysis_results = {}
        
    def load_data(self, file_path: str) -> bool:
        """Load Excel or CSV file"""
        try:
            if file_path.endswith('.csv'):
                self.data = pd.read_csv(file_path)
            elif file_path.endswith(('.xlsx', '.xls')):
                self.data = pd.read_excel(file_path)
            else:
                return False
            
            self.file_path = file_path
            return True
        except Exception as e:
            print(f"Error loading data: {e}")
            return False
    
    def analyze_data(self) -> Dict:
        """Complete AI analysis of data"""
        if self.data is None:
            return {"error": "No data loaded"}
        
        results = {
            "columns": self.analyze_columns(),
            "metrics": self.calculate_metrics(),
            "patterns": self.detect_patterns(),
            "relationships": self.find_relationships(),
            "time_series": self.detect_time_series(),
            "categories": self.analyze_categories()
        }
        
        self.analysis_results = results
        return results
    
    def analyze_columns(self) -> Dict:
        """Classify columns by type"""
        column_types = {}
        
        for col in self.data.columns:
            col_data = self.data[col]
            
            # Determine column type
            if pd.api.types.is_numeric_dtype(col_data):
                if col_data.nunique() < 10:
                    col_type = "categorical_numeric"
                else:
                    col_type = "numeric"
            elif pd.api.types.is_datetime64_any_dtype(col_data):
                col_type = "datetime"
            elif col_data.nunique() < len(col_data) * 0.5:
                col_type = "categorical"
            else:
                col_type = "text"
            
            column_types[col] = {
                "type": col_type,
                "unique_count": col_data.nunique(),
                "null_count": col_data.isnull().sum(),
                "sample_values": col_data.dropna().head(3).tolist()
            }
        
        return column_types
    
    def calculate_metrics(self) -> Dict:
        """Calculate key metrics from numeric columns"""
        metrics = {}
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            col_data = self.data[col].dropna()
            
            metrics[col] = {
                "sum": float(col_data.sum()),
                "mean": float(col_data.mean()),
                "median": float(col_data.median()),
                "std": float(col_data.std()),
                "min": float(col_data.min()),
                "max": float(col_data.max()),
                "count": int(len(col_data))
            }
        
        return metrics
    
    def detect_patterns(self) -> Dict:
        """Detect patterns and trends in data"""
        patterns = {
            "trends": [],
            "outliers": [],
            "correlations": []
        }
        
        # Detect trends in numeric columns
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            col_data = self.data[col].dropna()
            if len(col_data) > 1:
                # Simple trend detection
                if col_data.iloc[-1] > col_data.iloc[0]:
                    trend = "increasing"
                elif col_data.iloc[-1] < col_data.iloc[0]:
                    trend = "decreasing"
                else:
                    trend = "stable"
                
                patterns["trends"].append({
                    "column": col,
                    "trend": trend,
                    "change_percent": float((col_data.iloc[-1] - col_data.iloc[0]) / col_data.iloc[0] * 100) if col_data.iloc[0] != 0 else 0
                })
        
        # Detect correlations
        if len(numeric_cols) > 1:
            corr_matrix = self.data[numeric_cols].corr()
            for i in range(len(numeric_cols)):
                for j in range(i+1, len(numeric_cols)):
                    col1, col2 = numeric_cols[i], numeric_cols[j]
                    corr_value = corr_matrix.iloc[i, j]
                    
                    if abs(corr_value) > 0.5:  # Strong correlation
                        patterns["correlations"].append({
                            "column1": col1,
                            "column2": col2,
                            "correlation": float(corr_value),
                            "strength": "strong" if abs(corr_value) > 0.7 else "moderate"
                        })
        
        return patterns
    
    def find_relationships(self) -> List[Dict]:
        """Find relationships between columns"""
        relationships = []
        
        categorical_cols = [col for col, info in self.analyze_columns().items() 
                          if info["type"] in ["categorical", "categorical_numeric"]]
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        
        # Category to numeric relationships
        for cat_col in categorical_cols:
            for num_col in numeric_cols:
                if cat_col != num_col:
                    grouped = self.data.groupby(cat_col)[num_col].agg(['mean', 'sum', 'count'])
                    
                    relationships.append({
                        "dimension": cat_col,
                        "metric": num_col,
                        "type": "group_by",
                        "top_values": grouped.nlargest(5, 'sum').to_dict('index')
                    })
        
        return relationships
    
    def detect_time_series(self) -> Dict:
        """Detect time series data"""
        time_cols = []
        
        for col in self.data.columns:
            # Check if column name suggests date/time
            if any(keyword in col.lower() for keyword in ['date', 'time', 'day', 'month', 'year', 'created', 'updated']):
                try:
                    self.data[col] = pd.to_datetime(self.data[col])
                    time_cols.append(col)
                except:
                    pass
        
        return {
            "has_time_series": len(time_cols) > 0,
            "time_columns": time_cols,
            "date_range": {
                "start": str(self.data[time_cols[0]].min()) if time_cols else None,
                "end": str(self.data[time_cols[0]].max()) if time_cols else None
            } if time_cols else {}
        }
    
    def analyze_categories(self) -> Dict:
        """Analyze categorical data distribution"""
        categories = {}
        
        for col in self.data.columns:
            if self.data[col].nunique() < 20:  # Reasonable number of categories
                value_counts = self.data[col].value_counts()
                categories[col] = {
                    "distribution": value_counts.to_dict(),
                    "top_category": value_counts.index[0],
                    "category_count": len(value_counts)
                }
        
        return categories
    
    def generate_dashboards(self) -> List[Dict]:
        """AI generates dashboard configurations automatically"""
        if not self.analysis_results:
            self.analyze_data()
        
        dashboards = []
        
        # Dashboard 1: Executive Overview
        dashboards.append(self._create_executive_dashboard())
        
        # Dashboard 2: Trends & Patterns (if time series exists)
        if self.analysis_results["time_series"]["has_time_series"]:
            dashboards.append(self._create_trends_dashboard())
        
        # Dashboard 3: Category Analysis (if categories exist)
        if self.analysis_results["categories"]:
            dashboards.append(self._create_category_dashboard())
        
        # Dashboard 4: Relationships & Insights
        if self.analysis_results["relationships"]:
            dashboards.append(self._create_insights_dashboard())
        
        return dashboards
    
    def _create_executive_dashboard(self) -> Dict:
        """Create executive overview dashboard"""
        charts = []
        metrics = self.analysis_results["metrics"]
        
        # KPI Cards for top metrics
        for i, (col, values) in enumerate(list(metrics.items())[:4]):
            charts.append({
                "type": "kpi",
                "title": f"Total {col}",
                "metric": col,
                "value": values["sum"],
                "format": "number",
                "size": "small"
            })
        
        # Main chart - Top metric by category
        if self.analysis_results["relationships"]:
            rel = self.analysis_results["relationships"][0]
            charts.append({
                "type": "bar",
                "title": f"{rel['metric']} by {rel['dimension']}",
                "metric": rel["metric"],
                "dimension": rel["dimension"],
                "data": rel["top_values"],
                "size": "large"
            })
        
        return {
            "id": "executive_overview",
            "name": "Executive Overview",
            "priority": "high",
            "description": "Key metrics and high-level insights",
            "charts": charts
        }
    
    def _create_trends_dashboard(self) -> Dict:
        """Create trends analysis dashboard"""
        charts = []
        time_col = self.analysis_results["time_series"]["time_columns"][0]
        numeric_cols = list(self.analysis_results["metrics"].keys())[:3]
        
        for col in numeric_cols:
            charts.append({
                "type": "line",
                "title": f"{col} Over Time",
                "metric": col,
                "dimension": time_col,
                "size": "medium"
            })
        
        return {
            "id": "trends_analysis",
            "name": "Trends & Growth Analysis",
            "priority": "high",
            "description": "Time-based trends and patterns",
            "charts": charts
        }
    
    def _create_category_dashboard(self) -> Dict:
        """Create category analysis dashboard"""
        charts = []
        categories = self.analysis_results["categories"]
        
        for col, data in list(categories.items())[:4]:
            charts.append({
                "type": "pie",
                "title": f"{col} Distribution",
                "dimension": col,
                "data": data["distribution"],
                "size": "medium"
            })
        
        return {
            "id": "category_analysis",
            "name": "Category Analysis",
            "priority": "medium",
            "description": "Distribution across categories",
            "charts": charts
        }
    
    def _create_insights_dashboard(self) -> Dict:
        """Create insights and relationships dashboard"""
        charts = []
        
        # Correlation heatmap if multiple numeric columns
        if len(self.analysis_results["patterns"]["correlations"]) > 0:
            charts.append({
                "type": "heatmap",
                "title": "Correlation Matrix",
                "data": self.analysis_results["patterns"]["correlations"],
                "size": "large"
            })
        
        # Top relationships
        for rel in self.analysis_results["relationships"][:3]:
            charts.append({
                "type": "bar",
                "title": f"{rel['metric']} by {rel['dimension']}",
                "metric": rel["metric"],
                "dimension": rel["dimension"],
                "data": rel["top_values"],
                "size": "medium"
            })
        
        return {
            "id": "insights_relationships",
            "name": "Insights & Relationships",
            "priority": "medium",
            "description": "Data relationships and correlations",
            "charts": charts
        }
    
    def get_chart_data(self, chart_config: Dict) -> Dict:
        """Get actual data for a specific chart"""
        chart_type = chart_config["type"]
        
        if chart_type == "kpi":
            metric = chart_config["metric"]
            return {
                "value": self.analysis_results["metrics"][metric]["sum"],
                "label": metric
            }
        
        elif chart_type in ["bar", "line"]:
            metric = chart_config["metric"]
            dimension = chart_config["dimension"]
            
            grouped = self.data.groupby(dimension)[metric].sum().sort_values(ascending=False).head(10)
            
            return {
                "labels": grouped.index.tolist(),
                "values": grouped.values.tolist()
            }
        
        elif chart_type == "pie":
            dimension = chart_config["dimension"]
            value_counts = self.data[dimension].value_counts().head(10)
            
            return {
                "labels": value_counts.index.tolist(),
                "values": value_counts.values.tolist()
            }
        
        elif chart_type == "heatmap":
            numeric_cols = self.data.select_dtypes(include=[np.number]).columns
            corr_matrix = self.data[numeric_cols].corr()
            
            return {
                "columns": corr_matrix.columns.tolist(),
                "data": corr_matrix.values.tolist()
            }
        
        return {}
