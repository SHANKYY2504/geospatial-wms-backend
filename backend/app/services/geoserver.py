import os
import requests
from requests.auth import HTTPBasicAuth
from app.core.config import settings

class GeoServerService:
    def __init__(self):
        self.base_url = settings.GEOSERVER_URL
        self.auth = HTTPBasicAuth(
            settings.GEOSERVER_ADMIN_USER, 
            settings.GEOSERVER_ADMIN_PASSWORD
        )
        self.headers = {"Content-Type": "application/xml"}

    def _get_workspace_name(self, username: str) -> str:
        
        return f"{username}_ws"

    def create_workspace(self, username: str):
        """Ensures the user's workspace exists."""
        ws_name = self._get_workspace_name(username)
        url = f"{self.base_url}/rest/workspaces"
        
       
        check = requests.get(f"{url}/{ws_name}", auth=self.auth)
        if check.status_code == 200:
            return ws_name

       
        xml = f"<workspace><name>{ws_name}</name></workspace>"
        response = requests.post(url, data=xml, headers=self.headers, auth=self.auth)
        
        if response.status_code == 201:
            print(f"Created workspace: {ws_name}")
            return ws_name
        else:
            raise Exception(f"Failed to create workspace: {response.text}")

    def publish_geotiff(self, username: str, store_name: str, file_path: str):
        """
        Publishes a GeoTIFF by uploading the file content to GeoServer via REST.
        This avoids Docker volume sharing issues.
        """
        ws_name = self.create_workspace(username)
        
      
        url = f"{self.base_url}/rest/workspaces/{ws_name}/coveragestores/{store_name}/file.geotiff"
        
        with open(file_path, 'rb') as f:
            data = f.read()
        
        headers = {"Content-Type": "image/tiff"}
        
        response = requests.put(url, data=data, headers=headers, auth=self.auth)
        
        if response.status_code not in [200, 201]:
            raise Exception(f"Failed to publish GeoTIFF: {response.text}")
            
        return self.get_layer_metadata(ws_name, store_name)

    def publish_geojson(self, username: str, store_name: str, file_path: str):
        """
        Publishes a GeoJSON file.
        Note: Requires OGR plugin or standard Datastore support in GeoServer.
        """
        ws_name = self.create_workspace(username)
        
        url = f"{self.base_url}/rest/workspaces/{ws_name}/datastores/{store_name}/file.geojson"
        
        with open(file_path, 'rb') as f:
            data = f.read()
            
        headers = {"Content-Type": "application/json"}
        
        response = requests.put(url, data=data, headers=headers, auth=self.auth)
        
        if response.status_code not in [200, 201]:
            raise Exception(f"Failed to publish GeoJSON: {response.text}")

        return self.get_layer_metadata(ws_name, store_name)

    def get_layer_metadata(self, workspace: str, store_name: str):
        """
        Fetches the BBOX and WMS URL for the newly created layer.
        """
        
        layer_name = store_name 
        
        wms_url = f"{self.base_url}/{workspace}/wms"
        
        return {
            "workspace": workspace,
            "layer_name": layer_name,
            "qualified_name": f"{workspace}:{layer_name}",
            "wms_url": wms_url,
         
        }
    
    def delete_layer(self, workspace: str, store_name: str, layer_name: str):
        """
        Removes layer and its datastore/coveragestore from GeoServer.
        """
        layer_url = f"{self.base_url}/rest/workspaces/{workspace}/layers/{layer_name}"
        requests.delete(layer_url, auth=self.auth)

        cov_url = f"{self.base_url}/rest/workspaces/{workspace}/coveragestores/{store_name}?recurse=true"
        r_cov = requests.delete(cov_url, auth=self.auth)
        
        if r_cov.status_code == 404:
            data_url = f"{self.base_url}/rest/workspaces/{workspace}/datastores/{store_name}?recurse=true"
            requests.delete(data_url, auth=self.auth)
            
        print(f"Deleted layer {layer_name} and store {store_name} from GeoServer")


    
    def publish_style(self, workspace: str, style_name: str, file_path: str):
        """Uploads an SLD file to the workspace."""
       
        url = f"{self.base_url}/rest/workspaces/{workspace}/styles"
        headers = {"Content-Type": "application/vnd.ogc.sld+xml"}
        
   
        with open(file_path, 'rb') as f:
            data = f.read()
            
  
        response = requests.post(
            f"{url}?name={style_name}", 
            data=data, 
            headers=headers, 
            auth=self.auth
        )
        
        if response.status_code not in [200, 201]:
             raise Exception(f"Failed to publish style: {response.text}")
        return True

    def apply_style_to_layer(self, workspace: str, layer_name: str, style_name: str):
        """Updates the layer definition to use the new style as default."""
        url = f"{self.base_url}/rest/workspaces/{workspace}/layers/{layer_name}"
        
        
        xml = f"""
        <layer>
            <defaultStyle>
                <name>{style_name}</name>
                <workspace>{workspace}</workspace>
            </defaultStyle>
        </layer>
        """
        headers = {"Content-Type": "application/xml"}
        
        response = requests.put(url, data=xml, headers=headers, auth=self.auth)
        
        if response.status_code != 200:
            raise Exception(f"Failed to apply style: {response.text}")


geoserver_service = GeoServerService()