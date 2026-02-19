if __name__ == "__main__":
    import uvicorn
    import os
    
    # Hardcode Brother Printer Configuration for Raspberry Pi
    os.environ['BROTHER_PRINTER_BACKEND'] = 'usb'
    os.environ['BROTHER_PRINTER_IDENTIFIER'] = 'usb://0x04f9:0x209b'
    os.environ['BROTHER_PRINTER_MODEL'] = 'QL-800'
    os.environ['BROTHER_LABEL_NAME'] = '62'
    # Dynamic Label Detection (Overrides above defaults if successful)
    os.environ['BROTHER_LABEL_DETECT'] = 'True'
    
    # Set to 'True' ONLY if you have the specific Red/Black DK-22251 paper installed.
    # Otherwise, the printer will blink red and fail to print.
    os.environ['BROTHER_PRINTER_RED'] = 'False'
    
    print("-" * 40)
    print("STARTING LABEL STATION (RASPBERRY PI MODE)")
    print("-" * 40)
    print(f"Backend:      {os.environ['BROTHER_PRINTER_BACKEND']}")
    print(f"Printer ID:   {os.environ['BROTHER_PRINTER_IDENTIFIER']}")
    print(f"Model (Def):  {os.environ['BROTHER_PRINTER_MODEL']}")
    print(f"Auto-Detect:  {os.environ['BROTHER_LABEL_DETECT']}")
    print("-" * 40)
    
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
