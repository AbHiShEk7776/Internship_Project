import json

def parse_notebook_for_llm(filepath):
    #Opening File 
    with open (filepath,'r',encoding='utf-8') as f:
        notebook=json.load(f)

    report_context ={
            "developer notes":[], #Markdown Cells
            "Visualisations":[],  #Images(Charts as base64 encoded strings)
            "methodology":[], # Code Cells
            "metrics_and_tables":[]  #Text and HTML outputs (Tables or Statistic Scores or Pandas Dataframe)
            }
    total_outputs=0
    # Iterating through the cells to get the Dictionary Structure
    for cell in notebook.get("cells",[]):
        cell_type=cell.get("cell_type")
        source_code="".join(cell.get("source",[]))
        #For Markdown Cells 
        if cell_type=='markdown':
            report_context["developer notes"].append(source_code)
        #For Code Cells
        elif cell_type=='code':
            report_context["methodology"].append(source_code)
            outputs=cell.get("outputs",[])
            total_outputs+=len(outputs)
            #Getting the Output Cells
            for output in outputs:
                output_type=output.get("output_type")
                # print(f"Output type:{output_type}")
                if output_type=="stream" and "text" in output:
                    text=output["text"]
                    text_str="".join(text) if isinstance(text,list) else text
                    report_context["metrics_and_tables"].append(text_str)
                #For new JSON Format in Notebook Files
                elif output_type in ["execute_result","display_data"] and "data" in output:
                    data=output["data"]
                    #Text/html and text/plain Otput Format (Dataframes and Charts)
                    if "text/html" in data:
                        html=data["text/html"]
                        html_str="".join(html) if isinstance(html,list) else html
                        report_context["metrics_and_tables"].append(html_str)
                    elif "text/plain" in data:
                        plain_txt=data["text/plain"]
                        plain_str="".join(plain_txt) if isinstance(plain_txt,list) else plain_txt
                        report_context["metrics_and_tables"].append(plain_str)
                    #Image Format for Visualizations
                    elif "image/png" in data:
                        img=data["image/png"]
                        img_str="".join(img) if isinstance(img,list) else img
                        report_context["Visualisations"].append(img_str)
    print(f"total_outputs:{total_outputs}")
    return report_context

parsed_data=parse_notebook_for_llm("eda-and-cleaning.ipynb")
parsed_json_string=json.dumps(parsed_data,indent=4)
# print(parsed_data)
print(parsed_json_string)
