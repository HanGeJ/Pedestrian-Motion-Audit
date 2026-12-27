"""Check each gradient path against explicit derivatives on a synthetic batch."""
from fit_routes import base,step_loss
from fit_opt import torch,np,setwidth,sys

def main():
    base.init(sys.argv[1])
    torch.manual_seed(1818)
    x=torch.randn(19,26,dtype=torch.float64)
    y=torch.randn(19,11,2,dtype=torch.float64)
    base.Q=base.Q.double()
    for route in ('C10','C01'):
        n=setwidth(base.Net('E',42),6).double()
        layer=n.net[-1]
        with torch.no_grad():
            layer.weight.normal_(std=.3)
            layer.bias.normal_(std=.05)
        z=n.net[:-1](x)
        w=layer.weight.detach()
        c=layer(z).detach().reshape(-1,11,2)
        def gradient(q):
            r=q@c-y
            unit=r/torch.sqrt((r*r).sum(-1,keepdim=True)+1e-8)
            return (q.T@unit/(len(x)*11)).reshape(len(x),22)
        full=gradient(base.Q)
        low=gradient(n.Q)
        out=full.clone()
        if route=='C01':
            out[:,:4]=low[:,:4]
        hgrad=(out@w if route=='C01' else out[:,:4]@w[:4])
        true=step_loss(n,x,y,route)
        actual=torch.autograd.grad(true,tuple(n.parameters()))
        expected=list(torch.autograd.grad(z,tuple(n.net[:-1].parameters()),grad_outputs=hgrad))
        expected.extend([out.T@z.detach(),out.sum(0)])
        for got,want in zip(actual,expected,strict=True):
            torch.testing.assert_close(got,want,atol=1e-12,rtol=1e-12)
        print(route,'all gradients agree')
if __name__=='__main__':
    main()
