using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Text;
using System.Windows.Forms;
using Microsoft.Win32;

#if WALLET
[assembly: AssemblyTitle("SegQ Wallet")]
[assembly: AssemblyProduct("SegQ Wallet")]
[assembly: AssemblyDescription("Local PQSB vault management and public Bitcoin asset tracking")]
[assembly: AssemblyVersion("0.2.0.0")]
[assembly: AssemblyFileVersion("0.2.0.0")]
#endif

internal static class VaultKitLauncher
{
#if WALLET
    private const string Entry="wallet.pyw";
    private const string AppTitle="SegQ Wallet";
#else
    private const string Entry="vault.pyw";
    private const string AppTitle="SegQ VaultKit";
#endif
    private sealed class Python
    {
        public string Exe;
        public string Prefix;
        public Python(string exe, string prefix) { Exe=exe; Prefix=prefix; }
    }
    private static string Quote(string value)
    {
        return "\""+value.Replace("\"", "\\\"")+"\"";
    }
    private static IEnumerable<Python> Candidates()
    {
        string bundled=Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"runtime","python.exe");
        if(File.Exists(bundled))yield return new Python(bundled,"");
        foreach (RegistryHive hive in new [] {RegistryHive.CurrentUser,RegistryHive.LocalMachine})
        foreach (RegistryView view in new [] {RegistryView.Registry64,RegistryView.Registry32})
        {
            var found=new List<Python>();
            try
            {
                using (var root=RegistryKey.OpenBaseKey(hive,view))
                using (var versions=root.OpenSubKey(@"Software\Python\PythonCore"))
                {
                    if(versions!=null)
                    foreach(string version in versions.GetSubKeyNames())
                    using(var install=versions.OpenSubKey(version+@"\InstallPath"))
                    {
                        if(install==null)continue;
                        string dir=install.GetValue("") as string;
                        string exe=install.GetValue("ExecutablePath") as string;
                        if(String.IsNullOrEmpty(exe)&&!String.IsNullOrEmpty(dir))exe=Path.Combine(dir,"python.exe");
                        if(!String.IsNullOrEmpty(exe)&&File.Exists(exe))found.Add(new Python(exe,""));
                    }
                }
            } catch(System.Security.SecurityException) {} catch(UnauthorizedAccessException) {}
            foreach(var python in found)yield return python;
        }
        yield return new Python("py.exe","-3.12 ");
        yield return new Python("py.exe","-3 ");
        foreach(string dir in (Environment.GetEnvironmentVariable("PATH")??"").Split(';'))
        {
            if(dir.IndexOf("WindowsApps",StringComparison.OrdinalIgnoreCase)>=0)continue;
            string exe=null;
            try{exe=Path.Combine(dir.Trim().Trim('"'),"python.exe");}catch(ArgumentException){}
            if(exe!=null&&File.Exists(exe))yield return new Python(exe,"");
        }
    }
    private static int Run(Python python,string arguments,string folder,out string error)
    {
        var info=new ProcessStartInfo(python.Exe,python.Prefix+arguments);
        info.UseShellExecute=false;
        info.CreateNoWindow=true;
        info.WorkingDirectory=folder;
        info.RedirectStandardOutput=true;
        info.RedirectStandardError=true;
        info.StandardOutputEncoding=Encoding.UTF8;
        info.StandardErrorEncoding=Encoding.UTF8;
        info.EnvironmentVariables["PYTHONUTF8"]="1";
        info.EnvironmentVariables["PYTHONIOENCODING"]="utf-8";
        using(var process=Process.Start(info))
        {
            // Drain both streams asynchronously; never store output or vault contents on disk.
            var output=process.StandardOutput.ReadToEndAsync();
            var stderr=process.StandardError.ReadToEndAsync();
            process.WaitForExit();
            error=stderr.Result;
            return process.ExitCode;
        }
    }
    [STAThread]
    private static int Main(string[] args)
    {
        bool test=Array.IndexOf(args,"--self-test")>=0;
        Application.EnableVisualStyles();
        try
        {
            string installed=Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"app");
            bool packaged=File.Exists(Path.Combine(installed,Entry));
            string folder=packaged?installed:test?Path.Combine(Path.GetTempPath(),"SegQ-test-"+Guid.NewGuid().ToString("N")):
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"SegQ","VaultKit");
            if(!packaged) {
            Directory.CreateDirectory(folder);
            using(var stream=Assembly.GetExecutingAssembly().GetManifestResourceStream("VaultKit.Payload"))
            using(var archive=new ZipArchive(stream,ZipArchiveMode.Read))
            foreach(var entry in archive.Entries)
            {
                if(entry.FullName!="vault.pyw"&&entry.FullName!="wallet.pyw"&&entry.FullName!="wallet_core.py"&&entry.FullName!="vault_languages.py"&&entry.FullName!="holder.py"&&entry.FullName!="pqsb_local.py"&&!entry.FullName.StartsWith("engine/PQSB/",StringComparison.Ordinal))
                    throw new InvalidDataException("Unexpected application component.");
                string target=Path.GetFullPath(Path.Combine(folder,entry.FullName));
                if(!target.StartsWith(Path.GetFullPath(folder)+Path.DirectorySeparatorChar,StringComparison.OrdinalIgnoreCase))
                    throw new InvalidDataException("Invalid component path.");
                Directory.CreateDirectory(Path.GetDirectoryName(target));
                using(var input=entry.Open())
                using(var output=File.Create(target))input.CopyTo(output);
            }
            }
            Python selected=null;
            string error;
            foreach(var python in Candidates())
            {
                try
                {
                    if(Run(python,"-I -c "+Quote("import sys, tkinter; assert sys.version_info >= (3,10)"),folder,out error)==0)
                    {selected=python;break;}
                }catch(System.ComponentModel.Win32Exception){}catch(InvalidOperationException){}
            }
            if(selected==null)throw new InvalidOperationException(
                "Python 3.12 with Tcl/Tk is required.\n"+
                "Please install it from https://www.python.org/downloads/windows/ and reopen VaultKit.\n\n"+
                "需要安装含 Tcl/Tk 的 Python 3.12，安装后重新打开本应用。");
            int exit=Run(selected,"-I "+Quote(Path.Combine(folder,Entry))+(test?" --self-test":""),folder,out error);
            if(exit!=0)throw new InvalidOperationException("VaultKit could not start.\n\n"+error);
            return 0;
        }
        catch(Exception exception)
        {
            if(!test)MessageBox.Show(exception.Message,AppTitle,MessageBoxButtons.OK,MessageBoxIcon.Error);
            return 1;
        }
    }
}
