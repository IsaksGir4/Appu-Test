import boto3
import uuid
from django.conf import Settings
from typing import List, Dict, Any, Optional

dynamodb_resource = boto3.resource('dynamodb')

# verifica la conexion con la base de datos, si es encontrada, la guarda en una variable, sino entrega una exeption y notifica el error
try:
    table = dynamodb_resource.Table(Settings.DYNAMO_TABLE_NAME)
except Exception as e:
    print(f'Error: FAILED CONNECTION ON DYNAMODB: {e}')
    table = None

# funcion que, dentro un diccionario, le asigna un codigo aleatorio(en este caso secuencial) a un producto definido por una id, la terminologia es dict(codigoAleatorio, id)
def create_document(data: Dict[str, Any]) -> Dict[str, Any]:
    document_id = str(uuid.uuid4())
    data['id'] = document_id
    table.put_item(Item=data)
    return data

# Se le entrega un id a la funcion, tiene que devolver el producto asocioado a este id

def get_document_by_id(doc_id: str) -> Optional[Dict[str, Any]]:
    try:
        response =  table.get_iten(
            Key = {
                'id': doc_id,
            }
        )
        return response.get('Item')
    except Exception as e:
        print(f'Error: THE PRODUCT CANT BE FOUND: {e}')

    #se le entrega el nombre del documento, por lo que esta funcion nos retorna un elemento una lista de id en los que encaje el nombre del documento

def get_documents_by_name(name: str)-> List[Dict[str, Any]]:
        response = table.query(
            IndexName = 'NameIndex',
            KeyConditionExpression = boto3.dynamodb.conditions.Key('name').eq(name)
        )
        return response.get('Items', [])
    
def update_document(doc_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        update_expression = "SET " + ", ".join(f"#{k}=:{k}" for k in updates.keys())
        expression_attribute_names = {f"#{k}":k for k in updates.keys()}
        expression_attribute_values = {f":{k}": v for k, v in updates.items()}

        try: 
            response = table.update_item(Key={
                'id': doc_id,
            },
            UpdateExpression = update_expression,
            
            ExpressionAttributeNames = expression_attribute_names,
            
            ExpressionAttributeValues = expression_attribute_values,
            
            ReturnValues="ALL_NEW")
            return response.get('Attributes')
        except Exception as e:
            print(f"Error: CANT UPDATE THE DOCUMENT {doc_id}: {e}")
            return None
        
def delete_documents(doc_id: str) -> None:
     try:
          table.delete_item(
               Key={
                    'id': doc_id
               }
          )
    Exception as e: 

       