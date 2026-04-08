"""
Enhanced AI Data Analyzer for Universal Database Manager
Works with live MySQL databases and generates automatic dashboards
"""

import pandas as pd
import numpy as np
from datetime import datetime
import json
from typing import Dict, List, Any, Optional
from collections import Counter
from database_manager import UniversalDatabaseManager


class UniversalAIAnalyzer:
    """Enhanced AI analyzer that works with live databases"""
    
    def __init__(self, db_manager: UniversalDatabaseManager = None):
        self.db_manager = db_manager or UniversalDatabaseManager()
        self.current_connection = None
        self.current_table = None
        self.data = None
        self.analysis_results = {}
        
    def connect_to_database(self, connection_id: str = None) -> Dict[str, Any]:
        """Connect to specific database"""
        self.current_connection = connection_id
        connection = self.db_manager.get_connection(connection_id)
        
        if connection:
            connection.close()  # Just testing connection
            return {
                'success': True,
                'message': 'Connected to database successfully'
            }
        else:
            return {
                'success': False,
                'message': 'Failed to connect to database'
            }
    
    def analyze_table(self, table_name: str, connection_id: str = None) -> Dict[str, Any]:
        """
        Comprehensive AI analysis of a database table
        
        Args:
            table_name: Name of the table to analyze
            connection_id: Database connection to use
            
        Returns:
            Complete analysis results
        """
        self.current_table = table_name
        self.data = self.db_manager.get_table_data(table_name, limit=10000, connection_id=connection_id)
        
        if self.data.empty:
            return {"error": f"No data found in table {table_name}"}
        
        results = {
            "table_info": self._get_table_info(table_name, connection_id),
            "columns": self._analyze_columns(),
            "metrics": self._calculate_metrics(),
            "patterns": self._detect_patterns(),
            "relationships": self._find_relationships(),
            "time_series": self._detect_time_series(),
            "categories": self._analyze_categories(),
            "data_quality": self._assess_data_quality(),
            "business_insights": self._generate_business_insights()
        }
        
        self.analysis_results = results
        return results
    
    def analyze_entire_database(self, connection_id: str = None) -> Dict[str, Any]:
        """
        Analyze entire database and generate comprehensive insights
        
        Args:
            connection_id: Database connection to use
            
        Returns:
            Complete database analysis
        """
        tables = self.db_manager.get_tables(connection_id)
        if not tables:
            return {"error": "No tables found in database"}
        
        database_analysis = {
            "database_stats": self.db_manager.get_database_stats(connection_id),
            "tables": {},
            "cross_table_relationships": [],
            "database_insights": []
        }
        
        # Analyze each table
        for table in tables[:10]:  # Limit to 10 tables for performance
            print(f"Analyzing table: {table}")
            table_analysis = self.analyze_table(table, connection_id)
            database_analysis["tables"][table] = table_analysis
        
        # Find cross-table relationships
        database_analysis["cross_table_relationships"] = self._find_cross_table_relationships(tables, connection_id)
        
        # Generate database-level insights
        database_analysis["database_insights"] = self._generate_database_insights(database_analysis)
        
        return database_analysis
    
    def _get_table_info(self, table_name: str, connection_id: str = None) -> Dict[str, Any]:
        """Get basic table information"""
        schema = self.db_manager.get_table_schema(table_name, connection_id)
        
        return {
            "name": table_name,
            "row_count": len(self.data),
            "column_count": len(self.data.columns),
            "schema": schema,
            "primary_keys": [col for col, info in schema.items() if 'PRI' in str(info.get('key', ''))],
            "foreign_keys": [col for col, info in schema.items() if 'MUL' in str(info.get('key', ''))]
        }
    
    def _analyze_columns(self) -> Dict[str, Any]:
        """Enhanced column analysis"""
        column_analysis = {}
        
        for col in self.data.columns:
            col_data = self.data[col]
            
            # Determine data type and category
            if pd.api.types.is_numeric_dtype(col_data):
                if col_data.nunique() < 10 and col_data.nunique() < len(col_data) * 0.1:
                    col_type = "categorical_numeric"
                    category = "dimension"
                else:
                    col_type = "numeric"
                    category = "measure"
            elif pd.api.types.is_datetime64_any_dtype(col_data):
                col_type = "datetime"
                category = "time"
            elif col_data.nunique() < len(col_data) * 0.5:
                col_type = "categorical"
                category = "dimension"
            else:
                col_type = "text"
                category = "dimension"
            
            # Advanced analysis
            analysis = {
                "type": col_type,
                "category": category,
                "unique_count": col_data.nunique(),
                "null_count": col_data.isnull().sum(),
                "null_percentage": (col_data.isnull().sum() / len(col_data)) * 100,
                "sample_values": col_data.dropna().head(5).tolist(),
                "cardinality": "high" if col_data.nunique() > len(col_data) * 0.9 else "low",
                "is_key": col_data.nunique() == len(col_data) and col_data.nunique() > 1,
                "distribution_type": self._analyze_distribution(col_data)
            }
            
            # Add numeric-specific analysis
            if col_type == "numeric":
                analysis.update(self._analyze_numeric_column(col_data))
            
            # Add categorical-specific analysis
            elif col_type in ["categorical", "categorical_numeric"]:
                analysis.update(self._analyze_categorical_column(col_data))
            
            column_analysis[col] = analysis
        
        return column_analysis
    
    def _analyze_numeric_column(self, col_data: pd.Series) -> Dict[str, Any]:
        """Analyze numeric column"""
        col_data_clean = col_data.dropna()
        
        return {
            "min": float(col_data_clean.min()),
            "max": float(col_data_clean.max()),
            "mean": float(col_data_clean.mean()),
            "median": float(col_data_clean.median()),
            "std": float(col_data_clean.std()),
            "skewness": float(col_data_clean.skew()),
            "outlier_count": len(col_data_clean[np.abs(col_data_clean - col_data_clean.mean()) > 3 * col_data_clean.std()]),
            "zero_count": int((col_data_clean == 0).sum()),
            "negative_count": int((col_data_clean < 0).sum())
        }
    
    def _analyze_categorical_column(self, col_data: pd.Series) -> Dict[str, Any]:
        """Analyze categorical column"""
        value_counts = col_data.value_counts()
        
        return {
            "top_values": value_counts.head(10).to_dict(),
            "entropy": float(-sum((p := v/len(col_data)) * np.log2(p) for v in value_counts.values())),
            "concentration": float(value_counts.iloc[0] / len(col_data)) if len(value_counts) > 0 else 0
        }
    
    def _analyze_distribution(self, col_data: pd.Series) -> str:
        """Analyze data distribution pattern"""
        if pd.api.types.is_numeric_dtype(col_data):
            col_clean = col_data.dropna()
            if len(col_clean) < 3:
                return "insufficient_data"
            
            skewness = col_clean.skew()
            if abs(skewness) < 0.5:
                return "normal"
            elif skewness > 0.5:
                return "right_skewed"
            else:
                return "left_skewed"
        else:
            return "categorical"
    
    def _calculate_metrics(self) -> Dict[str, Any]:
        """Calculate comprehensive metrics"""
        metrics = {}
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            col_data = self.data[col].dropna()
            
            if len(col_data) > 0:
                metrics[col] = {
                    "sum": float(col_data.sum()),
                    "mean": float(col_data.mean()),
                    "median": float(col_data.median()),
                    "std": float(col_data.std()),
                    "min": float(col_data.min()),
                    "max": float(col_data.max()),
                    "count": int(len(col_data)),
                    "growth_rate": self._calculate_growth_rate(col_data),
                    "trend": self._detect_trend(col_data)
                }
        
        return metrics
    
    def _calculate_growth_rate(self, col_data: pd.Series) -> float:
        """Calculate growth rate if data appears sequential"""
        if len(col_data) < 2:
            return 0.0
        
        try:
            # Simple growth rate calculation
            first_val = col_data.iloc[0]
            last_val = col_data.iloc[-1]
            
            if first_val != 0:
                growth_rate = ((last_val - first_val) / first_val) * 100
                return float(growth_rate)
        except:
            pass
        
        return 0.0
    
    def _detect_trend(self, col_data: pd.Series) -> str:
        """Detect trend in numeric data"""
        if len(col_data) < 3:
            return "insufficient_data"
        
        # Simple trend detection using linear regression slope
        x = np.arange(len(col_data))
        y = col_data.values
        
        try:
            slope = np.polyfit(x, y, 1)[0]
            if slope > 0.01:
                return "increasing"
            elif slope < -0.01:
                return "decreasing"
            else:
                return "stable"
        except:
            return "no_trend"
    
    def _detect_patterns(self) -> Dict[str, Any]:
        """Advanced pattern detection"""
        patterns = {
            "trends": [],
            "outliers": [],
            "correlations": [],
            "seasonality": [],
            "anomalies": []
        }
        
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        
        # Detect trends
        for col in numeric_cols:
            col_data = self.data[col].dropna()
            if len(col_data) > 2:
                trend = self._detect_trend(col_data)
                growth_rate = self._calculate_growth_rate(col_data)
                
                patterns["trends"].append({
                    "column": col,
                    "trend": trend,
                    "growth_rate": growth_rate,
                    "confidence": "high" if abs(growth_rate) > 10 else "medium" if abs(growth_rate) > 5 else "low"
                })
        
        # Detect correlations
        if len(numeric_cols) > 1:
            corr_matrix = self.data[numeric_cols].corr()
            for i in range(len(numeric_cols)):
                for j in range(i+1, len(numeric_cols)):
                    col1, col2 = numeric_cols[i], numeric_cols[j]
                    corr_value = corr_matrix.iloc[i, j]
                    
                    if not np.isnan(corr_value) and abs(corr_value) > 0.5:
                        patterns["correlations"].append({
                            "column1": col1,
                            "column2": col2,
                            "correlation": float(corr_value),
                            "strength": "strong" if abs(corr_value) > 0.7 else "moderate",
                            "direction": "positive" if corr_value > 0 else "negative"
                        })
        
        # Detect outliers
        for col in numeric_cols:
            col_data = self.data[col].dropna()
            if len(col_data) > 0 and col_data.std() > 0:
                outliers = col_data[np.abs(col_data - col_data.mean()) > 3 * col_data.std()]
                if len(outliers) > 0:
                    patterns["outliers"].append({
                        "column": col,
                        "outlier_count": len(outliers),
                        "outlier_percentage": (len(outliers) / len(col_data)) * 100,
                        "outlier_values": outliers.head(5).tolist()
                    })
        
        return patterns
    
    def _find_relationships(self) -> List[Dict[str, Any]]:
        """Find relationships between columns"""
        relationships = []
        
        column_info = self.analysis_results.get("columns", self._analyze_columns())
        
        # Find dimension-metric relationships
        dimensions = [col for col, info in column_info.items() 
                     if info["category"] == "dimension" and info["unique_count"] < 50]
        measures = [col for col, info in column_info.items() 
                   if info["category"] == "measure"]
        
        for dim in dimensions:
            for measure in measures:
                if dim != measure:
                    try:
                        grouped = self.data.groupby(dim)[measure].agg(['sum', 'mean', 'count']).fillna(0)
                        
                        # Sort by sum to get top values
                        top_values = grouped.nlargest(10, 'sum')
                        
                        relationships.append({
                            "dimension": dim,
                            "metric": measure,
                            "type": "group_by",
                            "relationship_strength": self._calculate_relationship_strength(dim, measure),
                            "top_values": top_values.to_dict('index'),
                            "total_categories": len(grouped)
                        })
                    except:
                        continue
        
        return relationships
    
    def _calculate_relationship_strength(self, dim_col: str, metric_col: str) -> str:
        """Calculate the strength of relationship between dimension and metric"""
        try:
            grouped = self.data.groupby(dim_col)[metric_col].std()
            variation = grouped.std()
            
            if variation > self.data[metric_col].std() * 0.5:
                return "strong"
            elif variation > self.data[metric_col].std() * 0.2:
                return "moderate"
            else:
                return "weak"
        except:
            return "unknown"
    
    def _detect_time_series(self) -> Dict[str, Any]:
        """Enhanced time series detection"""
        time_cols = []
        
        for col in self.data.columns:
            # Check if column suggests date/time
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in 
                   ['date', 'time', 'day', 'month', 'year', 'created', 'updated', 'timestamp']):
                try:
                    # Try to convert to datetime
                    self.data[col] = pd.to_datetime(self.data[col], errors='coerce')
                    if not self.data[col].isnull().all():
                        time_cols.append(col)
                except:
                    pass
        
        time_analysis = {
            "has_time_series": len(time_cols) > 0,
            "time_columns": time_cols
        }
        
        if time_cols:
            primary_time_col = time_cols[0]
            time_analysis.update({
                "date_range": {
                    "start": str(self.data[primary_time_col].min()),
                    "end": str(self.data[primary_time_col].max())
                },
                "time_granularity": self._detect_time_granularity(self.data[primary_time_col]),
                "data_freshness": self._assess_data_freshness(self.data[primary_time_col])
            })
        
        return time_analysis
    
    def _detect_time_granularity(self, time_col: pd.Series) -> str:
        """Detect the granularity of time data"""
        time_diffs = time_col.dropna().diff().dropna()
        
        if len(time_diffs) == 0:
            return "unknown"
        
        median_diff = time_diffs.median()
        
        if median_diff.days >= 365:
            return "yearly"
        elif median_diff.days >= 28:
            return "monthly"
        elif median_diff.days >= 1:
            return "daily"
        elif median_diff.seconds >= 3600:
            return "hourly"
        else:
            return "minute_or_less"
    
    def _assess_data_freshness(self, time_col: pd.Series) -> Dict[str, Any]:
        """Assess how fresh the data is"""
        latest_date = time_col.max()
        now = datetime.now()
        
        if pd.isnull(latest_date):
            return {"status": "no_data"}
        
        # Convert to datetime if needed
        if not isinstance(latest_date, datetime):
            latest_date = pd.to_datetime(latest_date)
            if pd.isnull(latest_date):
                return {"status": "invalid_date"}
        
        days_old = (now - latest_date).days
        
        if days_old <= 1:
            status = "very_fresh"
        elif days_old <= 7:
            status = "fresh"
        elif days_old <= 30:
            status = "moderate"
        else:
            status = "stale"
        
        return {
            "status": status,
            "days_old": days_old,
            "latest_date": str(latest_date)
        }
    
    def _analyze_categories(self) -> Dict[str, Any]:
        """Enhanced categorical analysis"""
        categories = {}
        
        for col in self.data.columns:
            if self.data[col].nunique() < min(50, len(self.data) * 0.5):
                value_counts = self.data[col].value_counts()
                categories[col] = {
                    "distribution": value_counts.head(20).to_dict(),
                    "top_category": str(value_counts.index[0]) if len(value_counts) > 0 else None,
                    "category_count": len(value_counts),
                    "concentration_ratio": float(value_counts.iloc[0] / value_counts.sum()) if len(value_counts) > 0 else 0,
                    "evenness": self._calculate_evenness(value_counts)
                }
        
        return categories
    
    def _calculate_evenness(self, value_counts: pd.Series) -> float:
        """Calculate distribution evenness (how evenly distributed the categories are)"""
        if len(value_counts) <= 1:
            return 1.0
        
        # Shannon evenness index
        proportions = value_counts / value_counts.sum()
        shannon_entropy = -sum(p * np.log(p) for p in proportions if p > 0)
        max_entropy = np.log(len(value_counts))
        
        return shannon_entropy / max_entropy if max_entropy > 0 else 0
    
    def _assess_data_quality(self) -> Dict[str, Any]:
        """Assess data quality"""
        total_cells = len(self.data) * len(self.data.columns)
        
        quality_metrics = {
            "completeness": {
                "total_cells": total_cells,
                "empty_cells": self.data.isnull().sum().sum(),
                "completeness_percentage": ((total_cells - self.data.isnull().sum().sum()) / total_cells) * 100
            },
            "uniqueness": {
                "duplicate_rows": len(self.data) - len(self.data.drop_duplicates()),
                "duplicate_percentage": ((len(self.data) - len(self.data.drop_duplicates())) / len(self.data)) * 100
            },
            "consistency": self._check_consistency(),
            "accuracy": self._check_accuracy()
        }
        
        # Overall quality score
        completeness_score = quality_metrics["completeness"]["completeness_percentage"] / 100
        uniqueness_score = 1 - (quality_metrics["uniqueness"]["duplicate_percentage"] / 100)
        
        quality_metrics["overall_score"] = (completeness_score + uniqueness_score) / 2
        quality_metrics["quality_grade"] = self._get_quality_grade(quality_metrics["overall_score"])
        
        return quality_metrics
    
    def _check_consistency(self) -> Dict[str, Any]:
        """Check data consistency"""
        consistency_issues = []
        
        for col in self.data.columns:
            if self.data[col].dtype == 'object':
                # Check for mixed case issues
                value_counts = self.data[col].value_counts()
                potential_duplicates = []
                
                for val in value_counts.index:
                    if isinstance(val, str):
                        similar_vals = [v for v in value_counts.index 
                                      if isinstance(v, str) and v.lower() == val.lower() and v != val]
                        if similar_vals:
                            potential_duplicates.append((val, similar_vals))
                
                if potential_duplicates:
                    consistency_issues.append({
                        "column": col,
                        "issue": "case_sensitivity",
                        "examples": potential_duplicates[:3]
                    })
        
        return {
            "issues_found": len(consistency_issues),
            "issues": consistency_issues
        }
    
    def _check_accuracy(self) -> Dict[str, Any]:
        """Check data accuracy indicators"""
        accuracy_indicators = {
            "negative_values_in_positive_contexts": [],
            "extreme_outliers": [],
            "impossible_dates": []
        }
        
        # Check for negative values in likely positive contexts
        for col in self.data.select_dtypes(include=[np.number]).columns:
            if any(keyword in col.lower() for keyword in ['age', 'price', 'cost', 'amount', 'quantity', 'count']):
                negative_count = (self.data[col] < 0).sum()
                if negative_count > 0:
                    accuracy_indicators["negative_values_in_positive_contexts"].append({
                        "column": col,
                        "negative_count": int(negative_count)
                    })
        
        return accuracy_indicators
    
    def _get_quality_grade(self, score: float) -> str:
        """Convert quality score to grade"""
        if score >= 0.9:
            return "Excellent"
        elif score >= 0.8:
            return "Good"
        elif score >= 0.7:
            return "Fair"
        elif score >= 0.6:
            return "Poor"
        else:
            return "Very Poor"
    
    def _generate_business_insights(self) -> List[Dict[str, Any]]:
        """Generate business insights from analysis"""
        insights = []
        
        # Top performing categories
        if self.analysis_results.get("relationships"):
            for rel in self.analysis_results["relationships"][:3]:
                if rel["top_values"]:
                    top_item = list(rel["top_values"].keys())[0]
                    top_value = list(rel["top_values"].values())[0]
                    
                    insights.append({
                        "type": "top_performer",
                        "title": f"Top {rel['dimension']}: {top_item}",
                        "description": f"{top_item} leads in {rel['metric']} with {top_value['sum']:.2f}",
                        "priority": "high",
                        "metric": rel["metric"],
                        "dimension": rel["dimension"]
                    })
        
        # Growth trends
        if self.analysis_results.get("patterns", {}).get("trends"):
            for trend in self.analysis_results["patterns"]["trends"]:
                if trend["trend"] == "increasing" and trend["growth_rate"] > 10:
                    insights.append({
                        "type": "growth_opportunity",
                        "title": f"{trend['column']} showing strong growth",
                        "description": f"{trend['column']} has grown by {trend['growth_rate']:.1f}%",
                        "priority": "high",
                        "metric": trend["column"]
                    })
                elif trend["trend"] == "decreasing" and trend["growth_rate"] < -10:
                    insights.append({
                        "type": "declining_metric",
                        "title": f"{trend['column']} declining",
                        "description": f"{trend['column']} has declined by {abs(trend['growth_rate']):.1f}%",
                        "priority": "high",
                        "metric": trend["column"]
                    })
        
        # Data quality insights
        if self.analysis_results.get("data_quality"):
            quality = self.analysis_results["data_quality"]
            if quality["completeness"]["completeness_percentage"] < 80:
                insights.append({
                    "type": "data_quality",
                    "title": "Data completeness issue",
                    "description": f"Only {quality['completeness']['completeness_percentage']:.1f}% of data is complete",
                    "priority": "medium"
                })
        
        return insights
    
    def _find_cross_table_relationships(self, tables: List[str], connection_id: str = None) -> List[Dict[str, Any]]:
        """Find relationships between different tables"""
        relationships = []
        
        # This is a simplified version - in production, you'd want more sophisticated relationship detection
        for i, table1 in enumerate(tables):
            for table2 in tables[i+1:]:
                # Check for common column names that might indicate relationships
                schema1 = self.db_manager.get_table_schema(table1, connection_id)
                schema2 = self.db_manager.get_table_schema(table2, connection_id)
                
                common_columns = set(schema1.keys()) & set(schema2.keys())
                if common_columns:
                    relationships.append({
                        "table1": table1,
                        "table2": table2,
                        "relationship_type": "potential_join",
                        "common_columns": list(common_columns)
                    })
        
        return relationships
    
    def _generate_database_insights(self, database_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate database-level insights"""
        insights = []
        
        # Database size insight
        db_stats = database_analysis.get("database_stats", {})
        if db_stats.get("database_size_mb", 0) > 1000:  # > 1GB
            insights.append({
                "type": "database_size",
                "title": "Large database detected",
                "description": f"Database size: {db_stats['database_size_mb']:.2f} MB",
                "priority": "medium"
            })
        
        # Table count insight
        table_count = db_stats.get("table_count", 0)
        if table_count > 20:
            insights.append({
                "type": "complexity",
                "title": "Complex database structure",
                "description": f"Database contains {table_count} tables",
                "priority": "low"
            })
        
        return insights
    
    def generate_auto_dashboards(self, table_name: str = None, connection_id: str = None) -> List[Dict[str, Any]]:
        """
        AI generates dashboard configurations automatically for database tables
        
        Args:
            table_name: Specific table to analyze, if None analyzes all tables
            connection_id: Database connection to use
            
        Returns:
            List of dashboard configurations
        """
        if table_name:
            # Analyze single table
            self.analyze_table(table_name, connection_id)
            return self._create_table_dashboards()
        else:
            # Analyze entire database
            analysis = self.analyze_entire_database(connection_id)
            return self._create_database_dashboards(analysis)
    
    def _create_table_dashboards(self) -> List[Dict[str, Any]]:
        """Create dashboards for a single table"""
        if not self.analysis_results:
            return []
        
        dashboards = []
        
        # Executive Dashboard
        dashboards.append(self._create_executive_dashboard())
        
        # Time Series Dashboard (if time columns exist)
        if self.analysis_results["time_series"]["has_time_series"]:
            dashboards.append(self._create_time_series_dashboard())
        
        # Category Analysis Dashboard
        if self.analysis_results["categories"]:
            dashboards.append(self._create_category_dashboard())
        
        # Data Quality Dashboard
        dashboards.append(self._create_data_quality_dashboard())
        
        return dashboards
    
    def _create_database_dashboards(self, database_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create dashboards for entire database"""
        dashboards = []
        
        # Database Overview Dashboard
        dashboards.append({
            "id": "database_overview",
            "name": "Database Overview",
            "priority": "high",
            "description": "High-level database statistics and insights",
            "charts": self._create_database_overview_charts(database_analysis)
        })
        
        # Add table-specific dashboards for key tables
        tables = list(database_analysis.get("tables", {}).keys())[:5]  # Top 5 tables
        for table_name in tables:
            self.current_table = table_name
            self.analysis_results = database_analysis["tables"][table_name]
            table_dashboards = self._create_table_dashboards()
            
            # Add table name prefix to differentiate
            for dashboard in table_dashboards:
                dashboard["name"] = f"{table_name} - {dashboard['name']}"
                dashboard["id"] = f"{table_name}_{dashboard['id']}"
                dashboards.append(dashboard)
        
        return dashboards
    
    def _create_database_overview_charts(self, database_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create charts for database overview"""
        charts = []
        
        db_stats = database_analysis.get("database_stats", {})
        
        # Database size KPI
        charts.append({
            "type": "kpi",
            "title": "Database Size",
            "value": db_stats.get("database_size_mb", 0),
            "format": "MB",
            "size": "small"
        })
        
        # Table count KPI
        charts.append({
            "type": "kpi",
            "title": "Total Tables",
            "value": db_stats.get("table_count", 0),
            "format": "number",
            "size": "small"
        })
        
        # Largest tables chart
        if db_stats.get("largest_tables"):
            largest_tables = db_stats["largest_tables"][:10]
            charts.append({
                "type": "bar",
                "title": "Largest Tables by Size",
                "data": {
                    "labels": [table["table_name"] for table in largest_tables],
                    "values": [table["size_mb"] for table in largest_tables]
                },
                "format": "MB",
                "size": "large"
            })
        
        return charts
    
    def _create_executive_dashboard(self) -> Dict[str, Any]:
        """Create executive overview dashboard"""
        charts = []
        metrics = self.analysis_results.get("metrics", {})
        
        # KPI Cards for top metrics
        for i, (col, values) in enumerate(list(metrics.items())[:4]):
            charts.append({
                "type": "kpi",
                "title": f"Total {col}",
                "metric": col,
                "value": values["sum"],
                "format": "number",
                "size": "small",
                "trend": values.get("trend", "stable"),
                "growth_rate": values.get("growth_rate", 0)
            })
        
        # Main performance chart
        relationships = self.analysis_results.get("relationships", [])
        if relationships:
            rel = relationships[0]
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
            "description": "Key metrics and high-level business insights",
            "charts": charts
        }
    
    def _create_time_series_dashboard(self) -> Dict[str, Any]:
        """Create time series analysis dashboard"""
        charts = []
        time_info = self.analysis_results["time_series"]
        time_col = time_info["time_columns"][0]
        metrics = list(self.analysis_results.get("metrics", {}).keys())[:3]
        
        for metric in metrics:
            charts.append({
                "type": "line",
                "title": f"{metric} Over Time",
                "metric": metric,
                "dimension": time_col,
                "size": "medium",
                "time_granularity": time_info.get("time_granularity", "daily")
            })
        
        return {
            "id": "time_series_analysis",
            "name": "Time Series Analysis", 
            "priority": "high",
            "description": "Trends and patterns over time",
            "charts": charts
        }
    
    def _create_category_dashboard(self) -> Dict[str, Any]:
        """Create category analysis dashboard"""
        charts = []
        categories = self.analysis_results["categories"]
        
        for col, data in list(categories.items())[:6]:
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
            "description": "Distribution across different categories",
            "charts": charts
        }
    
    def _create_data_quality_dashboard(self) -> Dict[str, Any]:
        """Create data quality dashboard"""
        charts = []
        quality = self.analysis_results.get("data_quality", {})
        
        # Completeness KPI
        charts.append({
            "type": "kpi",
            "title": "Data Completeness",
            "value": quality.get("completeness", {}).get("completeness_percentage", 0),
            "format": "percentage",
            "size": "small"
        })
        
        # Quality Grade KPI
        charts.append({
            "type": "kpi",
            "title": "Quality Grade",
            "value": quality.get("quality_grade", "Unknown"),
            "format": "text",
            "size": "small"
        })
        
        return {
            "id": "data_quality",
            "name": "Data Quality",
            "priority": "medium",
            "description": "Data quality assessment and recommendations",
            "charts": charts
        }