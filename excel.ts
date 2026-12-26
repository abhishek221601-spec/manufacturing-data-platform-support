function main(workbook: ExcelScript.Workbook) {
  // Use a fresh workbook with the Operations Power Query loaded as a table.
  const source = workbook.getTable("Operations");
  if (!source || workbook.getWorksheet("Review")) throw new Error("Load Operations first and use a new review sheet.");
  const sheet = workbook.addWorksheet("Review");
  sheet.getRange("A1:F1").merge();
  sheet.getRange("A1").setValue("Manufacturing audit   /   Exception counts");
  const top = sheet.getRange("A1:F1");
  top.getFormat().getFill().setColor("#12334B");
  top.getFormat().getFont().setColor("#FFFFFF");
  top.getFormat().getFont().setBold(true);
  top.getFormat().setRowHeight(30);
  const pivot = workbook.addPivotTable("ShiftReview",source,sheet.getRange("A4"));
  for (const col of ["Line","Shift"]) pivot.addRowHierarchy(pivot.getHierarchy(col));
  pivot.addColumnHierarchy(pivot.getHierarchy("Stage"));
  pivot.addDataHierarchy(pivot.getHierarchy("Exceptions")).setSummarizeBy(ExcelScript.AggregationFunction.sum);
  sheet.getRange("G4:H7").setValues([["Line","B"],["Shift","Night"],["Before",""],["After",""]]);
  for (let i=6;i<=7;i++){
    sheet.getRange("H"+i).setFormula('=XLOOKUP(1,(Operations[Line]=$H$4)*(Operations[Shift]=$H$5)*(Operations[Stage]=G'+i+'),Operations[Rate],"Check filters")');
  }
  sheet.getRange("H6:H7").setNumberFormat("0.0%");
  sheet.getRange("H4:H5").getFormat().getFont().setColor("#146BC0");
  sheet.getRange("A1:H20").getFormat().setColumnWidth(100);
  sheet.activate();
}
