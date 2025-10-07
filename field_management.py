import networkx as nx
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime
import json
import os

class FieldManager:
    def __init__(self):
        self.fields = []
        self.field_graph = nx.Graph()
        self.connections = []
        self.load_fields()
    
    def load_fields(self):
        """Load fields from storage or initialize with empty data"""
        try:
            if os.path.exists('fields_data.json'):
                with open('fields_data.json', 'r') as f:
                    data = json.load(f)
                    self.fields = data.get('fields', [])
                    self.connections = data.get('connections', [])
                    self._rebuild_graph()
        except Exception as e:
            print(f"Error loading fields: {e}")
            self.fields = []
    
    def save_fields(self):
        """Save fields to storage"""
        try:
            data = {
                'fields': self.fields,
                'connections': self.connections
            }
            with open('fields_data.json', 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving fields: {e}")
    
    def add_field(self, field_data):
        """Add a new field to the management system"""
        try:
            field_id = f"field_{len(self.fields) + 1}"
            field_data['id'] = field_id
            field_data['created_date'] = datetime.now().isoformat()
            
            self.fields.append(field_data)
            
            # Add node to graph
            self.field_graph.add_node(field_id, **field_data)
            
            # Create connections based on proximity and irrigation type
            self._create_field_connections(field_id, field_data)
            
            self.save_fields()
            return field_id
        except Exception as e:
            raise Exception(f"Error adding field: {str(e)}")
    
    def _create_field_connections(self, field_id, field_data):
        """Create connections between fields based on proximity and shared resources"""
        try:
            for existing_field in self.fields[:-1]:  # Exclude the just-added field
                existing_id = existing_field['id']
                
                # Calculate distance
                distance = self._calculate_distance(
                    field_data['latitude'], field_data['longitude'],
                    existing_field['latitude'], existing_field['longitude']
                )
                
                # Connect fields if they're close or share irrigation systems
                should_connect = (
                    distance < 0.01 or  # Close proximity (roughly 1km)
                    field_data['irrigation_type'] == existing_field['irrigation_type'] or
                    field_data['crop_type'] == existing_field['crop_type']
                )
                
                if should_connect:
                    self.field_graph.add_edge(field_id, existing_id, distance=distance)
                    self.connections.append({
                        'from': field_id,
                        'to': existing_id,
                        'type': 'proximity' if distance < 0.01 else 'shared_resource',
                        'distance': distance
                    })
        except Exception as e:
            print(f"Error creating connections: {e}")
    
    def _calculate_distance(self, lat1, lon1, lat2, lon2):
        """Calculate distance between two points using Haversine formula"""
        try:
            from math import radians, cos, sin, asin, sqrt
            
            # Convert to radians
            lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
            
            # Haversine formula
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
            return 2 * asin(sqrt(a))
        except Exception:
            return 0.0
    
    def _rebuild_graph(self):
        """Rebuild the NetworkX graph from stored data"""
        try:
            self.field_graph.clear()
            
            # Add nodes
            for field in self.fields:
                self.field_graph.add_node(field['id'], **field)
            
            # Add edges
            for connection in self.connections:
                self.field_graph.add_edge(
                    connection['from'], 
                    connection['to'],
                    **connection
                )
        except Exception as e:
            print(f"Error rebuilding graph: {e}")
    
    def get_all_fields(self):
        """Get all fields data"""
        return self.fields
    
    def create_field_network_graph(self):
        """Create an interactive network visualization of fields"""
        try:
            if not self.fields:
                return None
            
            # Get positions using spring layout
            pos = nx.spring_layout(self.field_graph, k=1, iterations=50)
            
            # Prepare node data
            node_x = []
            node_y = []
            node_text = []
            node_color = []
            node_size = []
            
            crop_colors = {
                'Wheat': '#DAA520',
                'Corn': '#FFD700',
                'Rice': '#98FB98',
                'Soybeans': '#8FBC8F',
                'Tomatoes': '#FF6347',
                'Potatoes': '#DEB887',
                'Cotton': '#F5F5DC'
            }
            
            for node in self.field_graph.nodes():
                x, y = pos[node]
                node_x.append(x)
                node_y.append(y)
                
                field_data = self.field_graph.nodes[node]
                crop_type = field_data.get('crop_type', 'Unknown')
                area = field_data.get('area', 1)
                
                node_text.append(f"Field: {field_data.get('name', node)}<br>"
                               f"Crop: {crop_type}<br>"
                               f"Area: {area} ha<br>"
                               f"Irrigation: {field_data.get('irrigation_type', 'N/A')}")
                
                node_color.append(crop_colors.get(crop_type, '#888888'))
                node_size.append(max(10, area * 5))  # Size based on area
            
            # Prepare edge data
            edge_x = []
            edge_y = []
            
            for edge in self.field_graph.edges():
                x0, y0 = pos[edge[0]]
                x1, y1 = pos[edge[1]]
                edge_x.extend([x0, x1, None])
                edge_y.extend([y0, y1, None])
            
            # Create the plot
            fig = go.Figure()
            
            # Add edges
            fig.add_trace(go.Scatter(
                x=edge_x, y=edge_y,
                line=dict(width=2, color='#888'),
                hoverinfo='none',
                mode='lines',
                name='Connections'
            ))
            
            # Add nodes
            fig.add_trace(go.Scatter(
                x=node_x, y=node_y,
                mode='markers+text',
                hovertemplate='%{text}<extra></extra>',
                text=[field.get('name', f'Field {i+1}') for i, field in enumerate(self.fields)],
                textposition="middle center",
                marker=dict(
                    size=node_size,
                    color=node_color,
                    line=dict(width=2, color='white')
                ),
                name='Fields',
                hovertext=node_text
            ))
            
            fig.update_layout(
                title="Field Network Management System",
                showlegend=False,
                hovermode='closest',
                margin=dict(b=20,l=5,r=5,t=40),
                annotations=[ dict(
                    text="Field connections based on proximity and shared resources",
                    showarrow=False,
                    xref="paper", yref="paper",
                    x=0.005, y=-0.002,
                    xanchor='left', yanchor='bottom',
                    font=dict(size=12)
                )],
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
            )
            
            return fig
        
        except Exception as e:
            print(f"Error creating network graph: {e}")
            return None
    
    def analyze_field_network(self):
        """Analyze the field network for optimization opportunities"""
        try:
            if not self.field_graph.nodes():
                return None
            
            analysis = {
                'total_fields': len(self.field_graph.nodes()),
                'total_connections': len(self.field_graph.edges()),
                'components': nx.number_connected_components(self.field_graph),
                'density': nx.density(self.field_graph),
                'avg_connections': np.mean([self.field_graph.degree(node) for node in self.field_graph.nodes()])
            }
            
            # Generate recommendations
            recommendations = []
            
            if analysis['density'] < 0.3:
                recommendations.append("Consider consolidating irrigation systems to improve field connectivity")
            
            if analysis['components'] > 1:
                recommendations.append("Some fields are isolated - consider adding shared infrastructure")
            
            if analysis['avg_connections'] < 2:
                recommendations.append("Low field connectivity - explore opportunities for resource sharing")
            
            # Find central fields (highest degree centrality)
            centrality = nx.degree_centrality(self.field_graph)
            central_field = max(centrality.items(), key=lambda x: x[1])[0]
            field_name = self.field_graph.nodes[central_field].get('name', central_field)
            recommendations.append(f"Field '{field_name}' is most central - consider it for main infrastructure")
            
            analysis['recommendations'] = recommendations
            return analysis
            
        except Exception as e:
            print(f"Error analyzing network: {e}")
            return None
    
    def get_field_by_id(self, field_id):
        """Get specific field data by ID"""
        try:
            for field in self.fields:
                if field['id'] == field_id:
                    return field
            return None
        except Exception:
            return None
    
    def update_field(self, field_id, updates):
        """Update field information"""
        try:
            for i, field in enumerate(self.fields):
                if field['id'] == field_id:
                    self.fields[i].update(updates)
                    self.field_graph.nodes[field_id].update(updates)
                    self.save_fields()
                    return True
            return False
        except Exception as e:
            print(f"Error updating field: {e}")
            return False
    
    def remove_field(self, field_id):
        """Remove a field from the system"""
        try:
            # Remove from fields list
            self.fields = [f for f in self.fields if f['id'] != field_id]
            
            # Remove from graph
            if field_id in self.field_graph.nodes():
                self.field_graph.remove_node(field_id)
            
            # Remove connections
            self.connections = [c for c in self.connections 
                              if c['from'] != field_id and c['to'] != field_id]
            
            self.save_fields()
            return True
        except Exception as e:
            print(f"Error removing field: {e}")
            return False
