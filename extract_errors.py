import csv
import json
from collections import defaultdict

def extract_conversation_errors(input_file, output_file):
    # Словарь для хранения уникальных conversation.id и соответствующих ошибок
    conversation_errors = defaultdict(list)
    
    with open(input_file, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        
        for row in reader:
            try:
                # Парсим JSON из поля LogMessage
                log_message = json.loads(row['LogMessage'])
                conversation_id = log_message.get('conversation.id', '')
                
                # Извлекаем ошибку из тела сообщения
                if 'message' in log_message:
                    message_parts = log_message['message'].split('||||BODY:')
                    if len(message_parts) > 1:
                        body = message_parts[1].split('||||')[0]
                        try:
                            body_json = json.loads(body)
                            # Проверяем наличие warnings (там обычно содержатся ошибки)
                            if 'warnings' in body_json and isinstance(body_json['warnings'], list):
                                for warning in body_json['warnings']:
                                    if 'details' in warning and 'supplier.error' in warning['details']:
                                        error_data = warning['details']['supplier.error']
                                        error_str = (
                                            f"code: {error_data.get('code', 'N/A')}, "
                                            f"type: {error_data.get('type', 'N/A')}, "
                                            f"text: {error_data.get('text', 'N/A')}"
                                        )
                                        if error_str and conversation_id:
                                            # Добавляем в словарь, если еще нет такой ошибки для этого conversation.id
                                            if error_str not in conversation_errors[conversation_id]:
                                                conversation_errors[conversation_id].append(error_str)
                        except json.JSONDecodeError:
                            pass
            except json.JSONDecodeError:
                continue
    
    # Записываем результаты в новый CSV-файл
    with open(output_file, 'w', encoding='utf-8', newline='') as outfile:
        writer = csv.writer(outfile)
        writer.writerow(['Conversation ID', 'Error Details'])
        
        for conv_id, errors in conversation_errors.items():
            # Объединяем все ошибки для одного conversation.id через точку с запятой
            writer.writerow([conv_id, '; '.join(errors)])

# Пример использования
input_csv = 'query_data.csv'
output_csv = 'conversation_errors.csv'
extract_conversation_errors(input_csv, output_csv)