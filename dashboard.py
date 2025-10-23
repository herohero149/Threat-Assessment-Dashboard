import matplotlib.pyplot as plt
import matplotlib.animation as animation
import seaborn as sns
import pandas as pd
import numpy as np
from matplotlib.patches import Rectangle
from typing import Dict, List
import config
from data_logger import DataLogger

class ThreatDashboard:
    def __init__(self):
        """Initialize the threat assessment dashboard."""
        self.data_logger = DataLogger()
        self.fig, self.axes = plt.subplots(2, 2, figsize=(15, 10))
        self.fig.suptitle('Threat Assessment Dashboard', fontsize=16, fontweight='bold')
        
        # Configure plot style
        plt.style.use('dark_background')
        self.fig.patch.set_facecolor('black')
        
        # Initialize plots
        self.setup_plots()
        
    def setup_plots(self):
        """Setup the dashboard plot layout."""
        # Threat level distribution (top-left)
        self.ax_threat = self.axes[0, 0]
        self.ax_threat.set_title('Threat Level Distribution', fontweight='bold')
        
        # Object class distribution (top-right)
        self.ax_class = self.axes[0, 1]
        self.ax_class.set_title('Detected Object Classes', fontweight='bold')
        
        # Threat heatmap (bottom-left)
        self.ax_heatmap = self.axes[1, 0]
        self.ax_heatmap.set_title('Threat Location Heatmap', fontweight='bold')
        
        # Timeline (bottom-right)
        self.ax_timeline = self.axes[1, 1]
        self.ax_timeline.set_title('Threat Detection Timeline', fontweight='bold')
        
        plt.tight_layout()
    
    def update_dashboard(self):
        """Update all dashboard components with latest data."""
        # Get recent data
        recent_events = self.data_logger.get_recent_events(limit=1000)
        stats = self.data_logger.get_threat_statistics()
        
        if not recent_events.empty:
            self.update_threat_distribution(stats['threat_levels'])
            self.update_class_distribution(stats['classes'])
            self.update_heatmap(recent_events)
            self.update_timeline(recent_events)
        
        plt.draw()
    
    def update_threat_distribution(self, threat_data: List[Dict]):
        """Update threat level pie chart."""
        self.ax_threat.clear()
        self.ax_threat.set_title('Threat Level Distribution', fontweight='bold')
        
        if threat_data:
            labels = [item['threat_level'].title() for item in threat_data]
            sizes = [item['count'] for item in threat_data]
            colors = ['darkred' if label.lower() == 'critical' else
                     'red' if label.lower() == 'high' else 
                     'orange' if label.lower() == 'medium' else 'green' 
                     for label in labels]
            
            wedges, texts, autotexts = self.ax_threat.pie(sizes, labels=labels, colors=colors, 
                                                         autopct='%1.1f%%', startangle=90)
            
            # Style the text
            for text in texts:
                text.set_color('white')
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
        else:
            self.ax_threat.text(0.5, 0.5, 'No Data Available', 
                               ha='center', va='center', transform=self.ax_threat.transAxes,
                               color='white', fontsize=12)
    
    def update_class_distribution(self, class_data: List[Dict]):
        """Update object class bar chart."""
        self.ax_class.clear()
        self.ax_class.set_title('Detected Object Classes', fontweight='bold')
        
        if class_data:
            classes = [item['class'] for item in class_data]
            counts = [item['count'] for item in class_data]
            
            bars = self.ax_class.bar(classes, counts, color='skyblue', alpha=0.7)
            self.ax_class.set_xlabel('Object Class', color='white')
            self.ax_class.set_ylabel('Detection Count', color='white')
            self.ax_class.tick_params(colors='white')
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                self.ax_class.text(bar.get_x() + bar.get_width()/2., height,
                                  f'{int(height)}', ha='center', va='bottom', color='white')
        else:
            self.ax_class.text(0.5, 0.5, 'No Data Available', 
                              ha='center', va='center', transform=self.ax_class.transAxes,
                              color='white', fontsize=12)
    
    def update_heatmap(self, events_df: pd.DataFrame):
        """Update threat location heatmap."""
        self.ax_heatmap.clear()
        self.ax_heatmap.set_title('Threat Location Heatmap', fontweight='bold')
        
        if not events_df.empty:
            # Create heatmap grid
            grid_size = config.HEATMAP_GRID_SIZE
            heatmap_data = np.zeros((grid_size, grid_size))
            
            # Normalize coordinates to grid
            max_x = events_df['center_x'].max() if events_df['center_x'].max() > 0 else 1
            max_y = events_df['center_y'].max() if events_df['center_y'].max() > 0 else 1
            
            for _, event in events_df.iterrows():
                grid_x = min(int((event['center_x'] / max_x) * (grid_size - 1)), grid_size - 1)
                grid_y = min(int((event['center_y'] / max_y) * (grid_size - 1)), grid_size - 1)
                
                # Weight by threat level
                weight = 5 if event['threat_level'] == 'critical' else 3 if event['threat_level'] == 'high' else 2 if event['threat_level'] == 'medium' else 1
                heatmap_data[grid_y, grid_x] += weight
            
            # Create heatmap
            im = self.ax_heatmap.imshow(heatmap_data, cmap='hot', interpolation='bilinear')
            self.ax_heatmap.set_xlabel('X Position', color='white')
            self.ax_heatmap.set_ylabel('Y Position', color='white')
            self.ax_heatmap.tick_params(colors='white')
            
            # Add colorbar
            cbar = plt.colorbar(im, ax=self.ax_heatmap)
            cbar.set_label('Threat Intensity', color='white')
            cbar.ax.yaxis.set_tick_params(color='white')
            cbar.ax.yaxis.label.set_color('white')
        else:
            self.ax_heatmap.text(0.5, 0.5, 'No Data Available', 
                                ha='center', va='center', transform=self.ax_heatmap.transAxes,
                                color='white', fontsize=12)
    
    def update_timeline(self, events_df: pd.DataFrame):
        """Update threat detection timeline."""
        self.ax_timeline.clear()
        self.ax_timeline.set_title('Threat Detection Timeline', fontweight='bold')
        
        if not events_df.empty:
            # Convert timestamp to datetime
            events_df['datetime'] = pd.to_datetime(events_df['timestamp'])
            
            # Group by time intervals and threat level
            events_df['time_bin'] = events_df['datetime'].dt.floor('30S')  # 30-second bins
            timeline_data = events_df.groupby(['time_bin', 'threat_level']).size().unstack(fill_value=0)
            
            # Plot stacked area chart
            if not timeline_data.empty:
                colors = {'critical': 'darkred', 'high': 'red', 'medium': 'orange', 'low': 'green'}
                timeline_data.plot(kind='area', stacked=True, ax=self.ax_timeline, 
                                  color=[colors.get(col, 'gray') for col in timeline_data.columns],
                                  alpha=0.7)
                
                self.ax_timeline.set_xlabel('Time', color='white')
                self.ax_timeline.set_ylabel('Threat Count', color='white')
                self.ax_timeline.tick_params(colors='white')
                self.ax_timeline.legend(title='Threat Level', loc='upper left')
        else:
            self.ax_timeline.text(0.5, 0.5, 'No Data Available', 
                                 ha='center', va='center', transform=self.ax_timeline.transAxes,
                                 color='white', fontsize=12)
    
    def show_dashboard(self):
        """Display the dashboard."""
        self.update_dashboard()
        plt.show(block=False)
        
    def save_dashboard(self, filename: str = 'threat_dashboard.png'):
        """Save dashboard as image."""
        self.update_dashboard()
        plt.savefig(filename, dpi=300, bbox_inches='tight', facecolor='black')
        print(f"Dashboard saved as {filename}")