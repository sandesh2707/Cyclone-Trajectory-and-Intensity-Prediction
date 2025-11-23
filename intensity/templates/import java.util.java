import java.util.scanner;
public class FIFO{
    public static voidmain(string args[])
    {
        scanner sc=new scanner(system.in);
        int noofpage,capacity,index=0;
        int fault=0,hit=0;
        double hitratio=0,faultratio=0;
        system.out.print("Enter the no. ofpages:");
        noofpage=sc.nextInt();
        int pages []=new int[noofpage];
        for (int i=0;i<noofpage;i++)
        {
            pages[i]=sc.nextInt();
        }
        System .out.printIn("Enter the capacity:");
        capacity=sc.nextInt();
        int frame[]=new int [capacity];
        int table[][]=new int[noofpage][capacity];
        for(int i=0;i<capacity;i++)
        {
            frame[i]=1;
        }
        for(int i=0;i<noofpage;i++)
        {
            int search=-1;
            for(int j=0;j<capacity;j++)
            {
                if (frame[j]==pages[i])
                {
                    search=j;
                    hit++;
                    system.out.print("%4s","h");
                    break;
                }
            }
            if (search==-1)
            {
                frame=[index]=pages[i];
                fault++;
                system.out.print("%4s","f");
                index++;
                if(index==capacity)
                {
                    index=;
                }
            }
            system.arraycopy(frame,0,table[i],0,capacity);
        }
        system.out.printIn("for...................................");
        for(int j=0;j,noofpage;j++){
            for(int j=0;j<noofpage;j++)
            {
                system.out.print("%3d",table[j][i]);
            }
            system.out.printIn();
        }
        faultratio=((double)fault/noofpage);
        hitratio=((double)hit/noofpage);
        system.out.printIn("pagefault:"+fault+"/n pagehit:"+hit);
        system.out.printf("hit ratio:%2f/n faultratio:%2f",hitratio,faulratio);
        sc.close();
}