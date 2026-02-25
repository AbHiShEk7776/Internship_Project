import nbformat
import json
import time
import logging
start_time=time.time()
logging.basicConfig(level=logging.WARNING, format='%(levelname)s: %(message)s')
def parse_nbformat(filepath):
    
    report_context ={
            "metadata": {"status": "success", "error_message": None, "filepath": filepath},
            "developer notes":[], #Markdown Cells
            "Visualisations":[],  #Images(Charts as base64 encoded strings)
            "methodology":[], # Code Cells
            "metrics_and_tables":[],  #Text and HTML outputs (Tables or Statistic Scores or Pandas Dataframe)
            "errors":[],
            "chronological_map":[]
            }
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            notebook = nbformat.read(f, as_version=4)
            
    except FileNotFoundError:
        report_context["metadata"]["status"] = "failed"
        report_context["metadata"]["error_message"] = "File not found."
        logging.error(f"File not found: {filepath}")
        return report_context
        
    except nbformat.reader.NotJSONError:
        report_context["metadata"]["status"] = "failed"
        report_context["metadata"]["error_message"] = "Invalid format: Not a valid JSON/Jupyter file."
        logging.error(f"Invalid format: {filepath} is not a valid Jupyter Notebook.")
        return report_context
        
    except PermissionError:
        report_context["metadata"]["status"] = "failed"
        report_context["metadata"]["error_message"] = "Permission denied: Cannot read file."
        logging.error(f"Permission denied reading {filepath}")
        return report_context
        
    except Exception as e:
        report_context["metadata"]["status"] = "failed"
        report_context["metadata"]["error_message"] = f"Unexpected I/O error: {str(e)}"
        logging.error(f"Unexpected error reading {filepath}: {str(e)}")
        return report_context
    imagecounter=0
   
    
    for index, cell in enumerate(notebook.cells):
        try:
            cell_id=index+1
            report_context["chronological_map"].append(
                {
                "cell_index": cell_id,
                "cell_type": cell.cell_type
                }
            )
            if cell.cell_type=='markdown':
                if cell.source.strip():
                    report_context["developer notes"].append({
                        "cell_index":cell_id,
                        "content": cell.source
                        })
            elif cell.cell_type=='code':
                if cell.source.strip():
                    report_context["methodology"].append({
                        "cell_index":cell_id,
                        "execution count":cell.get('execution_count',None),
                        "content": cell.source
                        })
                error_output=[]
                for output in cell.outputs:
                    if output.output_type=='stream':
                        report_context["metrics_and_tables"].append({
                        "cell_index":cell_id,
                        "execution count":cell.get('execution_count',None),
                        "content": output.text

                        })
                    elif output.output_type in ["execute_result","display_data"]:
                        data=output.data

                        if "text/html" in data:
                            report_context["metrics_and_tables"].append({
                        "cell_index":cell_id,
                        "execution count":cell.get('execution_count',None),
                        "content": data['text/html']

                        })
                        elif "text/plain" in data:
                            report_context["metrics_and_tables"].append({
                        "cell_index":cell_id,
                        "execution count":cell.get('execution_count',None),
                        "content": data['text/plain']

                        })
                        elif "image/png" in data:
                            imagecounter+=1
                            img_id =f"figure_{imagecounter}"
                            report_context["Visualisations"].append({
                                
                        "image_id":img_id,
                        "Generated in":cell_id,
                        "content": data['image/png']

                        
                            })
                    elif output.output_type=='error':
                        error_trace="\n".join(output.traceback)
                        error_output.append(f"ERROR({output.ename}):{output.evalue}\n{error_trace}")
                        report_context.append({
                            "cell_index":cell_id,
                            "execution_count":cell.get("execution_count",None),
                            "outputs":error_output
        
                        })
        except Exception as e:
            # Catch errors in individual cells 
            logging.warning(f"Internal error parsing cell {index + 1} in {filepath}: {str(e)}")
            # Inject a warning into the output section so the LLM knows data is missing
            report_context["metrics_and_tables"].append({
                "cell_index": index + 1,
                "outputs": [f"[SYSTEM WARNING: Parser failed to extract this cell's data due to format error: {str(e)}]"]
            })
            continue
                    
    return report_context

parsed_data=parse_nbformat("wheat-disease-efficientnet-b3-pytorch-92acc.ipynb")
parsed_json_string=json.dumps(parsed_data,indent=4)
# print(parsed_data)
print(parsed_json_string)
end_time=time.time()
print(f"Time Elapsed:{end_time-start_time}")

# def clean_parsed_data(parsed_data):
#     markdown_text="\n\n".join(parsed_data.get("developer notes",[]))
#     codes_text="\n\n".join(parsed_data.get("methodology",[]))
#     outputs_text="\n\n".join(parsed_data.get("metrics_and_tables",[]))
#     Errors_text="\n\n".join(parsed_data.get("errors",[]))
    
#     clean_context={"Notebook_contents":{}}
#     if markdown_text.strip():
#         clean_context["Notebook_contents"]["Markdown_Notes"]= markdown_text
#     if codes_text.strip():
#         clean_context["Notebook_contents"]["Python_Code"]= codes_text
#     if outputs_text.strip():
#         clean_context["Notebook_contents"]["Output_text"]= outputs_text
#     if Errors_text.strip():
#         clean_context["Notebook_contents"]["Errors_text"]=Errors_text
    
#     return json.dumps(clean_context,indent=4)

# clean_data=clean_parsed_data(parsed_data)
# print(clean_data)