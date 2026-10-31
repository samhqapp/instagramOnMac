#!/usr/bin/env python3
"""Headless preparation state and root-identity contract; no application starts."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

SOURCES={
"fixture/Manager.java":r'''package fixture; public class Manager {
 public final Store A0V=new Store();public Manager(){A0V.A01.add(new X.CXg());}
 public static class Store{public java.util.List<Object>A01=new java.util.ArrayList<>();}
 public static class Model{public java.util.List<Object>A0x=java.util.List.of(new Object());}
}''',
"X/CXg.java":r'''package X;public class CXg{public fixture.Manager.Model A05=new fixture.Manager.Model();}''',
"androidx/fragment/app/FragmentContainerView.java":r'''package androidx.fragment.app;public class FragmentContainerView{
 public FragmentContainerView(android.content.Context c,android.util.AttributeSet a,fixture.Manager m){}
}''',
"com/instagram/modal/TransparentModalActivity.java":r'''package com.instagram.modal;
import android.content.pm.*;public class TransparentModalActivity extends android.app.Activity{
 public int backs;public final fixture.Manager manager=new fixture.Manager();
 final android.content.res.Resources resources=new android.content.res.Resources(new android.content.res.AssetManager(),new android.util.DisplayMetrics(),android.content.res.Configuration.macapkPhoneDefaults());
 public TransparentModalActivity() throws java.io.IOException{setIntent(new android.content.Intent().putExtra("fragment_name","clips_camera"));}
 public fixture.Manager renamedManager(){return manager;}
 public String getPackageName(){return "com.instagram.android";}
 public android.content.res.Resources getResources(){return resources;}
 public android.content.res.AssetManager getAssets(){return resources.getAssets();}
 public android.content.res.Resources.Theme getTheme(){return resources.newTheme();}
 public void onBackPressed(){backs++;}
 public PackageManager getPackageManager(){return new PackageManager(){
  public PackageInfo getPackageInfo(String n,int f){PackageInfo p=new PackageInfo();p.versionName="445.0.0.45.83";return p;}
  public ApplicationInfo getApplicationInfo(String n,int f){return new ApplicationInfo();}
  public java.util.List<ResolveInfo>queryIntentActivities(android.content.Intent i,int f){return java.util.List.of();}
  public int checkPermission(String p,String n){return PERMISSION_DENIED;}public boolean hasSystemFeature(String n){return false;}
  public String getInstallerPackageName(String n){return null;}
  public ServiceInfo getServiceInfo(android.content.ComponentName c,int f){return null;}
  public ProviderInfo getProviderInfo(android.content.ComponentName c,int f){return null;}
 };}
}''',
"fixture/PreparationContract.java":r'''package fixture;
import android.view.*;import android.widget.*;import com.macapk.loader.*;import com.instagram.modal.TransparentModalActivity;
public class PreparationContract{
 static Object field(String name)throws Exception{var f=InstagramMediaPreparationCompat.class.getDeclaredField(name);f.setAccessible(true);return f.get(null);}
 static int state()throws Exception{return (Integer)field("state");}
 static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void top(android.app.Activity a)throws Exception{var f=ActivityHost.class.getDeclaredField("stack");f.setAccessible(true);var q=(java.util.Deque<android.app.Activity>)f.get(null);q.clear();q.push(a);}
 static ViewGroup root(TransparentModalActivity a){ViewGroup r=(ViewGroup)a.getWindow().getDecorView();r.layout(0,0,786,1702);return r;}
 public static void main(String[]args)throws Exception{
  android.os.Looper.prepareMainLooper();TransparentModalActivity a=new TransparentModalActivity();top(a);ViewGroup ar=root(a);
  InstagramMediaPreparationCompat.onRootDraw(new FrameLayout(a));check(state()==0,"unrelated root selected");
  InstagramMediaPreparationCompat.onRootDraw(ar);check(state()==1,"waiting state missing");
  LinearLayout panel=(LinearLayout)field("statusPanel");check(panel!=null&&panel.getParent()==ar,"waiting panel root");
  check(panel.getAccessibilityLiveRegion()==View.ACCESSIBILITY_LIVE_REGION_POLITE,"status must be a polite live region");
  check(panel.getChildAt(0) instanceof ProgressBar&&((ProgressBar)panel.getChildAt(0)).isIndeterminate(),"waiting spinner missing");
  check(panel.getChildAt(0).getContentDescription()!=null&&panel.getChildAt(1).getContentDescription()!=null,"waiting accessibility labels missing");
  Runnable oldTimeout=(Runnable)field("timeout");check(oldTimeout!=null,"waiting timeout missing");
  InstagramMediaPreparationCompat.reportFailure(new FrameLayout(a),"offscreen");check(state()==1,"offscreen error changed state");
  InstagramMediaPreparationCompat.reportFailure(ar,"renderer-internal-detail");check(state()==2&&field("timeout")==null,"known error did not cancel waiting");
  InstagramMediaPreparationCompat.reportFramePresented(ar);check(state()==2,"generic swap erased known renderer failure");
  panel=(LinearLayout)field("statusPanel");check(panel.getChildAt(1) instanceof Button,"error recovery control missing");
  check(!((TextView)panel.getChildAt(0)).getText().toString().contains("renderer-internal-detail"),"internal error details exposed");
  panel.getChildAt(1).performClick();check(a.backs==1&&state()==0,"Back recovery did not clear status");
  TransparentModalActivity b=new TransparentModalActivity();top(b);ViewGroup br=root(b);InstagramMediaPreparationCompat.onRootDraw(br);check(state()==1,"new editor did not wait");
  oldTimeout.run();InstagramMediaPreparationCompat.reportFramePresented(ar);InstagramMediaPreparationCompat.reportFailure(ar,"old root");InstagramMediaPreparationCompat.onRootDetached(ar);
  check(state()==1&&field("editorRoot")==br,"old-root event or timeout changed new editor");
  ((Runnable)field("timeout")).run();check(state()==2,"bounded timeout did not show error");
  InstagramMediaPreparationCompat.reportFramePresented(br);check(state()==3&&field("statusPanel")==null&&field("timeout")==null,"owned successful frame did not recover timed-out preparation");
  InstagramMediaPreparationCompat.onRootDetached(br);check(state()==0&&field("editorRoot")==null,"detach did not release state");
  System.out.println("PASS preparation waiting/error/ready/timeout, cancellation, old-root isolation, accessible progress and Back recovery");
 }
}'''
}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",required=True,type=Path);p.add_argument("--jdk-home",required=True,type=Path);p.add_argument("--work-root",required=True,type=Path)
    p.add_argument("--source-overlay",action="store_true");a=p.parse_args();a.work_root.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="preparation-contract-",dir=a.work_root)as temporary:
        root=Path(temporary);files=[]
        for name,code in SOURCES.items():
            f=root/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(code);files.append(str(f))
        cp=os.pathsep.join(str(a.source/"runtime/build/lib"/n)for n in("android-framework.jar","macapk-loader.jar"))
        if a.source_overlay:files.append(str(a.source/"runtime/java/com/macapk/loader/InstagramMediaPreparationCompat.java"))
        subprocess.run([str(a.jdk_home/"bin/javac"),"-cp",cp,"-d",str(root),*files],check=True,timeout=30)
        subprocess.run([str(a.jdk_home/"bin/java"),"-Djava.awt.headless=true","-cp",str(root)+os.pathsep+cp,"fixture.PreparationContract"],check=True,timeout=15,env=dict(os.environ,MACAPK_LOG_LEVEL="99"))


if __name__=="__main__":main()
