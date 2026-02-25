import json
import time
start_time=time.time()
import logging

def parse_notebook_for_llm(filepath):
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
            notebook = json.load(f)
            
    except FileNotFoundError:
        report_context["metadata"]["status"] = "failed"
        report_context["metadata"]["error_message"] = "File not found."
        logging.error(f"File not found: {filepath}")
        return report_context
        
    except json.JSONDecodeError:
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
    # Iterating through the cells to get the Dictionary Structure
    for index,cell in enumerate(notebook.get("cells",[])):
        cell_id=index+1
        cell_type=cell.get("cell_type")
        report_context["chronological_map"].append(
            {
            "cell_index": cell_id,
            "cell_type": cell_type
            }
        )
        source_code="".join(cell.get("source",[]))
        #For Markdown Cells 
        if cell_type=='markdown':
            if source_code.strip():
                report_context["developer notes"].append({
                    "cell_index":cell_id,
                    "content": source_code
                    })
        #For Code Cells
        elif cell_type=='code':
            if source_code.strip():
                report_context["methodology"].append({
                    "cell_index":cell_id,
                    "execution count":cell.get('execution_count',None),
                    "content": source_code
                    })
            error_output=[]
            #Getting the Output Cells
            for output in cell.get("outputs",[]):
                if output.get("output_type")=='stream':
                    report_context["metrics_and_tables"].append({
                    "cell_index":cell_id,
                    "execution count":cell.get('execution_count',None),
                    "content": output.get("text")

                    })
                elif output.get("output_type") in ["execute_result","display_data"]:
                    data=output.get("data")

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
    return report_context

parsed_data=parse_notebook_for_llm("eda-and-cleaning.ipynb")
parsed_json_string=json.dumps(parsed_data,indent=4)
# print(parsed_data)
print(parsed_json_string)
end_time=time.time()
print(f"Time Elapsed:{end_time-start_time} s")
