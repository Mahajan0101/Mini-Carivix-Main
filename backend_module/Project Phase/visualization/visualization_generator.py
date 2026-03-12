"""
Visualization Generator - Creates visualizations based on data and visualization type
"""

import base64
import io
from typing import Dict, Any, List, Optional
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


class VisualizationGenerator:
    """
    Generates visualizations based on data and visualization type
    """
    
    def __init__(self):
        """Initialize the visualization generator"""
        self.figure = None
    
    def create_visualization(self, viz_type: str, data: pd.DataFrame, 
                            columns: List[str], intent: str) -> plt.Figure:
        """
        Create visualization based on type
        """
        self.figure = plt.figure(figsize=(10, 6))
        
        if data is None or data.empty:
            ax = self.figure.add_subplot(111)
            ax.text(0.5, 0.5, 'No data available', ha='center', va='center', fontsize=14)
            ax.set_axis_off()
            return self.figure
        
        viz_type_lower = viz_type.lower().strip() if viz_type else ""
        
        try:
            if "bar" in viz_type_lower:
                self._create_bar_chart(data, columns, intent)
            elif "line" in viz_type_lower:
                self._create_line_chart(data, columns, intent)
            elif "pie" in viz_type_lower:
                self._create_pie_chart(data, columns, intent)
            elif "scatter" in viz_type_lower:
                self._create_scatter_plot(data, columns, intent)
            elif "histogram" in viz_type_lower:
                self._create_histogram(data, columns, intent)
            elif "box" in viz_type_lower:
                self._create_box_plot(data, columns, intent)
            elif "area" in viz_type_lower:
                self._create_area_chart(data, columns, intent)
            elif "heatmap" in viz_type_lower:
                self._create_heatmap(data, columns, intent)
            elif "donut" in viz_type_lower:
                self._create_donut_chart(data, columns, intent)
            else:
                self._create_bar_chart(data, columns, intent)
        except Exception as e:
            ax = self.figure.add_subplot(111)
            ax.text(0.5, 0.5, f'Visualization error: {str(e)}', ha='center', va='center', fontsize=12)
            ax.set_axis_off()
        
        plt.tight_layout()
        return self.figure
    
    def _create_bar_chart(self, data: pd.DataFrame, columns: List[str], intent: str):
        """Create bar chart"""
        ax = self.figure.add_subplot(111)
        
        if len(columns) >= 1:
            col = columns[0]
            if col in data.columns:
                if data[col].dtype == 'object' or data[col].nunique() < 10:
                    counts = data[col].value_counts().head(10)
                    ax.bar(range(len(counts)), counts.values)
                    ax.set_xticks(range(len(counts)))
                    ax.set_xticklabels(counts.index, rotation=45, ha='right')
                else:
                    values = data[col].dropna().head(50)
                    ax.bar(range(len(values)), values.values)
                    ax.set_xticks([])
                ax.set_xlabel(col.replace('_', ' ').title())
                ax.set_ylabel('Count' if data[col].dtype == 'object' else 'Value')
        
        ax.set_title(f'{intent} Analysis')
        ax.grid(axis='y', alpha=0.3)
    
    def _create_line_chart(self, data: pd.DataFrame, columns: List[str], intent: str):
        """Create line chart"""
        ax = self.figure.add_subplot(111)
        
        if len(columns) >= 1:
            col = columns[0]
            if col in data.columns:
                values = data[col].dropna().head(50)
                ax.plot(range(len(values)), values.values, marker='o', linewidth=2)
                ax.set_xlabel('Index')
                ax.set_ylabel(col.replace('_', ' ').title())
        
        ax.set_title(f'{intent} Over Time')
        ax.grid(alpha=0.3)
    
    def _create_pie_chart(self, data: pd.DataFrame, columns: List[str], intent: str):
        """Create pie chart"""
        ax = self.figure.add_subplot(111)
        
        if len(columns) >= 1:
            col = columns[0]
            if col in data.columns:
                if data[col].dtype == 'object' or data[col].nunique() < 10:
                    counts = data[col].value_counts().head(6)
                    ax.pie(counts.values, labels=counts.index, autopct='%1.1f%%', startangle=90)
                else:
                    bins = pd.cut(data[col].dropna(), bins=5).value_counts()
                    ax.pie(bins.values, labels=[str(x) for x in bins.index], autopct='%1.1f%%', startangle=90)
        
        ax.set_title(f'{intent} Distribution')
    
    def _create_scatter_plot(self, data: pd.DataFrame, columns: List[str], intent: str):
        """Create scatter plot"""
        ax = self.figure.add_subplot(111)
        
        if len(columns) >= 2:
            x_col, y_col = columns[0], columns[1]
            if x_col in data.columns and y_col in data.columns:
                ax.scatter(data[x_col], data[y_col], alpha=0.6, edgecolors='black', linewidth=0.5)
                ax.set_xlabel(x_col.replace('_', ' ').title())
                ax.set_ylabel(y_col.replace('_', ' ').title())
        elif len(columns) >= 1:
            col = columns[0]
            if col in data.columns:
                ax.scatter(range(len(data)), data[col], alpha=0.6)
                ax.set_xlabel('Index')
                ax.set_ylabel(col.replace('_', ' ').title())
        
        ax.set_title(f'{intent} Scatter Analysis')
        ax.grid(alpha=0.3)
    
    def _create_histogram(self, data: pd.DataFrame, columns: List[str], intent: str):
        """Create histogram"""
        ax = self.figure.add_subplot(111)
        
        if len(columns) >= 1:
            col = columns[0]
            if col in data.columns:
                ax.hist(data[col].dropna(), bins=20, edgecolor='black', alpha=0.7)
                ax.set_xlabel(col.replace('_', ' ').title())
                ax.set_ylabel('Frequency')
        
        ax.set_title(f'{intent} Distribution')
        ax.grid(axis='y', alpha=0.3)
    
    def _create_box_plot(self, data: pd.DataFrame, columns: List[str], intent: str):
        """Create box plot"""
        ax = self.figure.add_subplot(111)
        
        if len(columns) >= 1:
            col = columns[0]
            if col in data.columns:
                bp = ax.boxplot(data[col].dropna(), vert=True, patch_artist=True)
                bp['boxes'][0].set_facecolor('lightblue')
                ax.set_ylabel(col.replace('_', ' ').title())
        
        ax.set_title(f'{intent} Box Plot')
        ax.grid(axis='y', alpha=0.3)
    
    def _create_area_chart(self, data: pd.DataFrame, columns: List[str], intent: str):
        """Create area chart"""
        ax = self.figure.add_subplot(111)
        
        if len(columns) >= 1:
            col = columns[0]
            if col in data.columns:
                values = data[col].dropna().head(50)
                ax.fill_between(range(len(values)), values.values, alpha=0.5)
                ax.plot(range(len(values)), values.values, linewidth=2)
                ax.set_xlabel('Index')
                ax.set_ylabel(col.replace('_', ' ').title())
        
        ax.set_title(f'{intent} Area Analysis')
        ax.grid(alpha=0.3)
    
    def _create_heatmap(self, data: pd.DataFrame, columns: List[str], intent: str):
        """Create heatmap"""
        ax = self.figure.add_subplot(111)
        
        numeric_cols = data.select_dtypes(include=[np.number]).columns.tolist()[:5]
        if len(numeric_cols) >= 2:
            corr_matrix = data[numeric_cols].corr()
            im = ax.imshow(corr_matrix, cmap='coolwarm', aspect='auto', vmin=-1, vmax=1)
            ax.set_xticks(range(len(corr_matrix.columns)))
            ax.set_yticks(range(len(corr_matrix.columns)))
            ax.set_xticklabels(corr_matrix.columns, rotation=45, ha='right')
            ax.set_yticklabels(corr_matrix.columns)
            plt.colorbar(im, ax=ax)
        else:
            ax.text(0.5, 0.5, 'Not enough numeric data for heatmap', ha='center', va='center')
            ax.set_axis_off()
        
        ax.set_title(f'{intent} Correlation Heatmap')
    
    def _create_donut_chart(self, data: pd.DataFrame, columns: List[str], intent: str):
        """Create donut chart"""
        ax = self.figure.add_subplot(111)
        
        if len(columns) >= 1:
            col = columns[0]
            if col in data.columns:
                if data[col].dtype == 'object' or data[col].nunique() < 10:
                    counts = data[col].value_counts().head(6)
                    wedges, texts, autotexts = ax.pie(counts.values, labels=counts.index, 
                                                       autopct='%1.1f%%', startangle=90,
                                                       wedgeprops={'width': 0.5})
                else:
                    bins = pd.cut(data[col].dropna(), bins=5).value_counts()
                    wedges, texts, autotexts = ax.pie(bins.values, labels=[str(x) for x in bins.index], 
                                                       autopct='%1.1f%%', startangle=90,
                                                       wedgeprops={'width': 0.5})
        
        ax.set_title(f'{intent} Donut Chart')
    
    def save_to_base64(self) -> Optional[str]:
        """Save visualization to base64 string"""
        if self.figure is None:
            return None
        
        try:
            buf = io.BytesIO()
            self.figure.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)
            img_base64 = base64.b64encode(buf.read()).decode('utf-8')
            buf.close()
            plt.close(self.figure)
            return img_base64
        except Exception as e:
            print(f"Error saving visualization: {e}")
            return None
    
    def save_to_file(self, filepath: str) -> bool:
        """Save visualization to file"""
        if self.figure is None:
            return False
        
        try:
            self.figure.savefig(filepath, format='png', dpi=100, bbox_inches='tight')
            plt.close(self.figure)
            return True
        except Exception as e:
            print(f"Error saving visualization to file: {e}")
            return False
