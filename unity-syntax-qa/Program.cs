using System;
using System.IO;
using System.Linq;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
class Program{
 static int Main(string[] args){
  var files=Directory.GetFiles(args[0],"*.cs",SearchOption.AllDirectories);int errors=0;
  foreach(var f in files){var tree=CSharpSyntaxTree.ParseText(File.ReadAllText(f),new CSharpParseOptions(LanguageVersion.Latest),path:f);foreach(var d in tree.GetDiagnostics().Where(d=>d.Severity==DiagnosticSeverity.Error)){Console.WriteLine(d);errors++;}}
  Console.WriteLine("UNITY_CSHARP_SYNTAX_QA "+files.Length+" files, "+errors+" syntax errors (not Unity compilation)");return errors==0?0:1;
 }
}
